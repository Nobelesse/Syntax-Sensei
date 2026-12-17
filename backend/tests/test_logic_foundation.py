"""Milestone 3.2 offline curriculum, source verification and safety tests."""
from pathlib import Path
import sqlite3

import pytest
from fastapi.testclient import TestClient

from backend.app import logic_foundation, logic_examples
from backend.app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(tmp_path / 'progress.sqlite3'))
    with TestClient(app) as c:
        yield c


def test_twelve_complete_chapters_offline(client):
    result = client.get('/api/logic')
    assert result.status_code == 200
    response = result.json()
    course = response['course']
    assert course['no_ollama_required'] is True
    assert course['release'] == 'phase3.2'
    assert len(course['chapters']) == 12
    assert all(ch['status'] == 'available' for ch in course['chapters'])
    assert response['studied_ids'] == []
    assert 'no course mastery' in course['completion_policy'].lower()


def test_chapters_have_complete_standards_and_independent_content(client):
    ids = []
    for i in range(1, 13):
        response = client.get(f'/api/logic/logic-{i:02d}')
        assert response.status_code == 200
        ch = response.json()['chapter']
        ids.append(ch['id'])
        assert ch['sequence'] == i
        assert len(ch['objectives']) >= 4
        assert len(ch['sections']) >= 4
        assert all(len(section['body'].split()) >= 50 for section in ch['sections'])
        assert len(ch['examples']) >= 2
        assert len(ch['exercises']) >= 3
        assert len(ch['knowledge_checks']) >= 2
        assert len(ch['concepts']) >= 6
        assert 'mastery are reserved' in ch['completion_rule'].lower()
        assert len(ch['flowchart']['nodes']) >= 5
        assert len(ch['flowchart']['edges']) >= 5
        assert ch['flowchart']['text_alternative']
        assert {e['difficulty'] for e in ch['exercises']} == {'beginner', 'intermediate', 'advanced'}
        for ex in ch['examples']:
            assert ex['pseudocode'] and len(ex['walkthrough']) >= 4
            assert 'expected_output' in ex
        for ex in ch['exercises']:
            assert ex['hint'] and ex['reference_solution'] and ex['review_criterion']
    assert len(set(ids)) == 12


def test_all_24_worked_examples_match_reference_implementations():
    chapters = logic_foundation.curriculum()['chapters']
    seen=set()
    for ch in chapters:
        for ex in ch['examples']:
            v = ex['verification']
            assert ex['id'] not in seen
            seen.add(ex['id'])
            function = getattr(logic_examples, v['function'])
            actual = function(*v['arguments'])
            # Numeric reference output uses transparent string rendering.
            if isinstance(actual, float) and actual.is_integer():
                actual = int(actual)
            assert str(actual) == str(v['expected']) == ex['expected_output'], ex['id']
    assert len(seen) == 24


def test_all_72_concepts_are_reviewed_and_contextual(client):
    seen=[]
    for ch in logic_foundation.curriculum()['chapters']:
        for concept in ch['concepts']:
            seen.append(concept['id'])
            lookup=client.get('/api/logic-concept', params={'chapter_id':ch['id'], 'term':concept['term']})
            assert lookup.status_code == 200, concept['id']
            assert lookup.json() == {'concept':concept, 'source':'reviewed_offline_logic'}
            assert all(concept.get(k) for k in ('name','meaning','example','common_mistake','context'))
    assert len(seen) == len(set(seen)) == 72


def test_unknown_terms_and_ids_are_not_invented(client):
    assert client.get('/api/logic/logic-99').status_code == 404
    assert client.get('/api/logic-concept',params={'chapter_id':'logic-01','term':'Unknown operator'}).status_code == 404
    assert client.get('/api/logic-concept',params={'chapter_id':'logic-99','term':'CPU'}).status_code == 404
    assert client.post('/api/logic/logic-99/progress',json={'completed':True}).status_code == 404
    assert client.post('/api/logic/logic-01/progress',json={'completed':'not a bool'}).status_code == 422
    assert client.get('/api/logic-concept',params={'chapter_id':'logic-01','term':'x'*81}).status_code == 422


def test_progress_saved_with_db_backup_and_legacy_preservation(tmp_path,monkeypatch):
    dbfile = tmp_path/'progress.sqlite3'
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(dbfile))
    with TestClient(app) as first:
        first.post('/api/lessons/python-hello/progress',json={'completed':True}).raise_for_status()
        first.post('/api/course-lessons/python-intro/progress',json={'completed':True}).raise_for_status()
        result=first.post('/api/logic/logic-01/progress',json={'completed':True})
        assert result.status_code==200
        assert result.json()['status']=='studied_only_not_assessed'
        assert result.json()['studied_ids']==['logic-01']
        assert first.get('/api/logic/logic-01').json()['studied'] is True
    backups=list(tmp_path.glob('progress.sqlite3.pre-phase3-2-*.bak'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as snap:
        assert snap.execute('SELECT COUNT(*) FROM course_lesson_progress WHERE course_id=?',('logic',)).fetchone()[0] == 0
        assert snap.execute('SELECT COUNT(*) FROM course_lesson_progress WHERE course_id=?',('python',)).fetchone()[0] == 1
        assert snap.execute('SELECT COUNT(*) FROM lesson_progress WHERE lesson_id=?',('python-hello',)).fetchone()[0] == 1
    with TestClient(app) as second:
        assert second.get('/api/logic').json()['studied_ids'] == ['logic-01']
        assert second.get('/api/courses/python').json()['completed_ids'] == ['python-intro']
        assert 'python-hello' in second.get('/api/bootstrap').json()['progress']['completed_ids']
        second.post('/api/logic/logic-02/progress',json={'completed':True}).raise_for_status()
        second.post('/api/logic/logic-01/progress',json={'completed':False}).raise_for_status()
        assert second.get('/api/logic').json()['studied_ids'] == ['logic-02']
    assert len(list(tmp_path.glob('progress.sqlite3.pre-phase3-2-*.bak'))) == 1


def test_phase3_1_inventory_does_not_change(client):
    response=client.get('/api/courses')
    assert response.status_code==200
    assert len(response.json()['courses'])==12
    assert sum(c['total_chapters'] for c in response.json()['courses'])==220
    assert response.json()['shared_logic']=='planned_phase_3_2' # Legacy response retained for backward compatibility.
    assert len(logic_foundation.curriculum()['chapters'])==12


def test_diagrams_graphs_connect_and_use_valid_nodes():
    for chapter in logic_foundation.curriculum()['chapters']:
        flow=chapter['flowchart']
        ids={n['id'] for n in flow['nodes']}
        assert len(ids)==len(flow['nodes'])
        assert {'start','decision','end'} <= ids
        assert {n['type'] for n in flow['nodes']} >= {'terminator','decision'}
        assert all(0<=n['x']<=720 and 0<=n['y']<=492 for n in flow['nodes'])
        assert all(e['source'] in ids and e['target'] in ids for e in flow['edges'])
        assert sum(bool(e['label']) for e in flow['edges']) >= 2
