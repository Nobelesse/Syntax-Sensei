"""Phase 3.4 Live Progress Fix: preservation, totals, security, activity persistence."""
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import learning_tracker
from backend.app.database import connect
from backend.app.main import app


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    target = tmp_path / 'learner.sqlite3'
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(target))
    with TestClient(app) as client:
        yield client, target


def test_initial_summary_uses_100_published_full_chapters_not_3_preview_lessons(isolated_db):
    client, _ = isolated_db
    r = client.get('/api/learning/summary')
    assert r.status_code == 200
    data = r.json()
    assert data['chapters_available'] == 100
    assert data['chapters_studied'] == 0
    assert data['legacy_python_total'] == 3
    assert data['progress_basis'] == 'published_python_c_cpp_java_r_and_logic_chapters_only'
    assert len(data['tracks']) == 13
    assert len([t for t in data['tracks'] if t['status'] == 'full_course']) == 6
    assert len([t for t in data['tracks'] if t['status'] == 'introductory_preview']) == 7
    assert data['course_completion_awarded'] is False


def test_real_studied_markers_update_course_wide_summary(isolated_db):
    client, _ = isolated_db
    assert client.post('/api/python/python-01/progress', json={'completed': True}).status_code == 200
    assert client.post('/api/logic/logic-01/progress', json={'completed': True}).status_code == 200
    result = client.get('/api/learning/summary').json()
    assert result['chapters_studied'] == 2
    assert result['study_percent'] == round(200 / 100)
    assert result['tracks'][0]['studied'] == 1
    assert next(t for t in result['tracks'] if t['id']=='logic')['studied'] == 1
    assert result['chapters_mastered'] == 0  # studied != mastered
    assert client.post('/api/python/python-01/progress', json={'completed': False}).status_code == 200
    assert client.get('/api/learning/summary').json()['chapters_studied'] == 1


def test_previous_preview_progress_remains_separate(isolated_db):
    client, _ = isolated_db
    assert client.post('/api/lessons/python-hello/progress', json={'completed': True}).status_code == 200
    data = client.get('/api/learning/summary').json()
    assert data['legacy_python_completed'] == 1
    assert data['chapters_studied'] == 0
    assert data['study_percent'] == 0


def test_visit_remains_after_api_calls_and_does_not_mark_studied(isolated_db):
    client, _ = isolated_db
    r = client.post('/api/learning/visits', json={'course_id': 'python', 'item_id': 'python-08', 'kind':'chapter'})
    assert r.status_code == 200
    visit = client.get('/api/learning/summary').json()['last_visited']
    assert visit['course_id'] == 'python' and visit['item_id'] == 'python-08'
    assert client.get('/api/learning/summary').json()['chapters_studied'] == 0
    with connect() as db:
        assert db.execute("SELECT count(*) FROM learning_visits").fetchone()[0] == 1
    # Opening the same item again updates its timestamp, not its activity count.
    assert client.post('/api/learning/visits', json={'course_id': 'python', 'item_id': 'python-08', 'kind':'chapter'}).status_code == 200
    with connect() as db:
        assert db.execute("SELECT count(*) FROM learning_visits").fetchone()[0] == 1


def test_visits_reject_unknown_or_mismatched_resources(isolated_db):
    client, _ = isolated_db
    bad = [('python','python-99','chapter'),('java','python-01','chapter'),
           ('python','/tmp/private.txt','lesson'),('logic','python-final','assessment')]
    for course,item,kind in bad:
        r = client.post('/api/learning/visits', json={'course_id':course,'item_id':item,'kind':kind})
        assert r.status_code in (422, 404)
    assert client.get('/api/learning/summary').json()['recent_visits'] == []


def test_course_previews_can_be_recorded_without_faking_full_course_completion(isolated_db):
    client, _ = isolated_db
    assert client.post('/api/learning/visits', json={'course_id':'r','item_id':'r','kind':'course'}).status_code == 200
    s = client.get('/api/learning/summary').json()
    assert s['last_visited']['course_id'] == 'r'
    assert s['chapters_available'] == 100
    assert s['course_completion_awarded'] is False


def test_migration_backups_existing_database_before_new_table(isolated_db):
    client, path = isolated_db
    # Lifespan migration occurs once after original backend schemas exist.
    backups = list(Path(str(path)).parent.glob('learner.sqlite3.pre-phase3-4-live-progress-*.bak'))
    assert len(backups) == 1
    import sqlite3
    with sqlite3.connect(backups[0]) as prior:
        assert prior.execute("SELECT count(*) FROM sqlite_master WHERE name='learning_visits'").fetchone()[0] == 0
    with sqlite3.connect(path) as current:
        assert current.execute("SELECT count(*) FROM sqlite_master WHERE name='learning_visits'").fetchone()[0] == 1
