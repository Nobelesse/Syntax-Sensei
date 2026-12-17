"""Phase 3.1 offline curriculum/regression tests (no Ollama required)."""
import sqlite3
import pytest
from fastapi.testclient import TestClient

from backend.app import course_engine
from backend.app.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(tmp_path/'progress.sqlite3'))
    with TestClient(app) as c:
        yield c


def test_twelve_tracks_220_chapters_and_only_twelve_preview_lessons(client):
    response=client.get('/api/courses')
    assert response.status_code==200
    data=response.json()
    assert len(data['courses'])==12
    assert {c['id'] for c in data['courses']}=={'python','java','c','cpp','r','javascript','html','css','sql','excel','powerbi','statistics'}
    assert sum(c['total_chapters'] for c in data['courses'])==220
    assert all(c['lesson_count_available']==1 and c['status']=='preview' for c in data['courses'])
    assert data['shared_logic']=='planned_phase_3_2'


def test_only_first_chapter_has_a_preview_and_other_chapters_are_planned(client):
    for overview in client.get('/api/courses').json()['courses']:
        response=client.get(f"/api/courses/{overview['id']}")
        assert response.status_code==200
        course=response.json()['course']
        assert course['chapters'][0]['lesson_ids']==[f"{overview['id']}-intro"]
        assert all(c['status']=='planned' and not c['lesson_ids'] for c in course['chapters'][1:])


def test_preview_lesson_content_and_reviewed_glossary(client):
    for overview in client.get('/api/courses').json()['courses']:
        lesson=client.get(f"/api/course-lessons/{overview['id']}-intro")
        assert lesson.status_code==200
        data=lesson.json()
        assert data['lesson']['code'] and data['lesson']['expected_output']
        assert len(data['concepts'])>=3
        for concept in data['concepts']:
            lookup=client.get("/api/concept-lookup", params={"course_id":overview["id"],"term":concept["term"]})
            assert lookup.status_code==200
            assert lookup.json()['source']=='reviewed_offline_preview'
            assert lookup.json()['concept']==concept


def test_catalog_missing_ids_dont_create_progress(client):
    assert client.get('/api/courses/unknown').status_code==404
    assert client.get('/api/course-lessons/unknown').status_code==404
    assert client.post('/api/course-lessons/unknown/progress',json={'completed':True}).status_code==404
    assert client.get('/api/concept-lookup',params={'course_id':'python','term':'unreviewed'}).status_code==404
    assert client.get('/api/concept-lookup',params={'course_id':'unknown','term':'print'}).status_code==404


def test_progress_persists_without_touching_legacy_lessons(tmp_path,monkeypatch):
    path=tmp_path/'progress.sqlite3'
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(path))
    with TestClient(app) as first:
        first.post('/api/lessons/python-hello/progress',json={'completed':True}).raise_for_status()
        first.post('/api/course-lessons/python-intro/progress',json={'completed':True}).raise_for_status()
        assert first.get('/api/courses/python').json()['completed_ids']==['python-intro']
    with TestClient(app) as again:
        assert again.get('/api/courses/python').json()['completed_ids']==['python-intro']
        assert 'python-hello' in again.get('/api/bootstrap').json()['progress']['completed_ids']
        again.post('/api/course-lessons/python-intro/progress',json={'completed':False}).raise_for_status()
        assert again.get('/api/courses/python').json()['completed_ids']==[]
        assert 'python-hello' in again.get('/api/bootstrap').json()['progress']['completed_ids']


def test_db_backup_created_before_first_course_schema(tmp_path,monkeypatch):
    path=tmp_path/'progress.sqlite3';monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(path))
    # Simulate a real Phase 2 database before Phase 3 is installed.
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE lesson_progress(lesson_id TEXT PRIMARY KEY, completed_at TEXT NOT NULL)')
        db.execute('INSERT INTO lesson_progress VALUES (?,?)',('python-hello','oldtimestamp'))
    with TestClient(app) as c:
        assert c.get('/api/courses').status_code==200
    backups=list(tmp_path.glob('progress.sqlite3.pre-phase3-1-*.bak'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as saved:
        assert saved.execute('SELECT lesson_id FROM lesson_progress').fetchone()[0]=='python-hello'
        assert saved.execute("SELECT count(*) FROM sqlite_master WHERE name='course_lesson_progress'").fetchone()[0]==0
    # Restart doesn't create more backups when migration already applied.
    with TestClient(app) as c:
        assert c.get('/api/courses').status_code==200
    assert len(list(tmp_path.glob('progress.sqlite3.pre-phase3-1-*.bak')))==1


def test_catalog_ids_unique_and_course_examples_well_formed():
    data=course_engine.catalog()
    assert len(data['lessons'])==12
    assert len({ch['id'] for c in data['courses'] for ch in c['chapters']})==220
    for lesson in data['lessons']:
        assert lesson['course_id'] in {c['id'] for c in data['courses']}
        assert lesson['status']=='preview' and lesson['version']==1
        assert len(lesson['explanation'])>=3
