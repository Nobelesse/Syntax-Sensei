"""Phase 3.3 assessment bank, deterministic grading, preservation and API tests."""
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from backend.app import assessment_bank
from backend.app.database import database_path
from backend.app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(tmp_path/'progress.sqlite3'))
    with TestClient(app) as c:
        yield c


def _start(c, aid='logic-01-test'):
    response=c.post(f'/api/assessments/{aid}/attempts')
    assert response.status_code==201, response.text
    return response.json()['attempt']


def _answers_from_private_bank(aid):
    questions=assessment_bank.for_id(aid)['questions']
    return {q['id']:q['answer'] for q in questions}


def test_inventory_all_12_tracks_with_scoped_assessments(client):
    d=client.get('/api/assessments').json()
    assessments=d['assessments']
    assert d['offline'] is True
    assert len(assessments)>=183
    assert sum(a['kind']=='lesson_quiz' for a in assessments)>=95
    assert sum(a['kind']=='chapter_test' for a in assessments)>=83
    assert sum(a['kind']=='course_final' for a in assessments)>=5
    assert {a['course_id'] for a in assessments}=={'logic','python','java','c','cpp','r','javascript','html','css','sql','excel','powerbi','statistics'}
    assert all(a['passing_percent']==70 for a in assessments)
    assert all(a['question_count']==(15 if a['kind']=='chapter_test' else (34 if a['id'] in ('c-final','r-final') else 36) if a['kind']=='course_final' else 5) for a in assessments)
    assert all('questions' not in a for a in assessments)


def test_java_chapters_and_final_are_published_but_out_of_range_rejected(client):
    assert client.get('/api/assessments/java-final').status_code==200
    assert client.post('/api/assessments/java-final/attempts').status_code==201
    assert client.post('/api/assessments/java-02-test/attempts').status_code==201
    assert client.post('/api/assessments/java-19-test/attempts').status_code==404


def test_no_solution_leak_before_submit(client):
    attempt=_start(client)
    assert attempt['status']=='in_progress'
    assert len(attempt['questions'])==15
    assert all('answer' not in q and 'explanation' not in q for q in attempt['questions'])
    assert 'review' not in attempt
    get=client.get(f"/api/attempts/{attempt['attempt_id']}").json()['attempt']
    assert get['questions']==attempt['questions']
    assert 'review' not in get


def test_every_question_type_is_present_in_published_bank():
    types={q['type'] for a in assessment_bank.catalog().values() for q in a['questions']}
    assert types=={'single_choice','multiple_choice','true_false','fill_blank','predict_output','find_bug'}
    assert all(q['explanation'] and q['topic'] for a in assessment_bank.catalog().values() for q in a['questions'])


def test_scoring_full_correct_and_review(client):
    attempt=_start(client)
    result=client.post(f"/api/attempts/{attempt['attempt_id']}/submit",json={'answers':_answers_from_private_bank('logic-01-test')})
    assert result.status_code==200, result.text
    saved=result.json()['attempt']
    assert saved['status']=='submitted' and saved['passed'] is True
    assert saved['earned_points']==saved['total_points']==15
    assert len(saved['review'])==15 and all(x['correct'] for x in saved['review'])
    assert all(x['explanation'] and x['correct_answer'] is not None for x in saved['review'])


def test_all_wrong_and_incomplete_are_not_passing(client):
    attempt=_start(client,'logic-01-quiz')
    result=client.post(f"/api/attempts/{attempt['attempt_id']}/submit",json={'answers':{}})
    assert result.status_code==200
    assert result.json()['attempt']['earned_points']==0
    assert result.json()['attempt']['passed'] is False
    assert all(not r['correct'] for r in result.json()['attempt']['review'])


def test_threshold_is_seventy_percent_exact(client):
    for correct_count, expected in [(10,False),(11,True)]:
        attempt=_start(client)
        subset=dict(list(_answers_from_private_bank('logic-01-test').items())[:correct_count])
        result=client.post(f"/api/attempts/{attempt['attempt_id']}/submit",json={'answers':subset})
        assert result.status_code==200
        assert result.json()['attempt']['passed'] is expected


def test_retakes_are_separate_and_double_submission_blocked(client):
    a=_start(client)
    client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':{}}).raise_for_status()
    assert client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':{}}).status_code==409
    b=_start(client)
    assert a['attempt_id']!=b['attempt_id']
    client.post(f"/api/attempts/{b['attempt_id']}/submit",json={'answers':_answers_from_private_bank('logic-01-test')}).raise_for_status()
    history=client.get('/api/assessments/history',params={'assessment_id':'logic-01-test'}).json()['attempts']
    assert len(history)==2
    assert sorted(h['earned_points'] for h in history)==[0,15]


def test_invalid_submission_rejected_without_consuming_attempt(client):
    attempt=_start(client)
    aid=attempt['attempt_id']
    qid=attempt['questions'][0]['id']
    for answers in [{'fake-id':'opt-0'},{qid:'opt-999'}, {qid:[1,2]}, {qid:'x'*1201}]:
        response=client.post(f'/api/attempts/{aid}/submit',json={'answers':answers})
        assert response.status_code==422
    multi=next(q for q in attempt['questions'] if q['type']=='multiple_choice')
    assert client.post(f'/api/attempts/{aid}/submit',json={'answers':{multi['id']:['opt-0','opt-0']}}).status_code==422
    assert client.get(f'/api/attempts/{aid}').json()['attempt']['status']=='in_progress'


def test_unknown_attempt_returns_not_found(client):
    assert client.get('/api/attempts/unknown').status_code==404
    assert client.post('/api/attempts/unknown/submit',json={'answers':{}}).status_code==404
    assert client.get('/api/assessments/history',params={'assessment_id':'bogus'}).status_code==404


def test_all_course_preview_quizzes_score_offline(client):
    for aid in [a for a in assessment_bank.catalog() if a.endswith('-intro-quiz')]:
        a=_start(client,aid)
        assert len(a['questions'])==5
        saved=client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':_answers_from_private_bank(aid)}).json()['attempt']
        assert saved['passed'] and saved['earned_points']==5, aid


def test_final_exam_has_36_questions_and_is_not_course_completion(client):
    a=_start(client,'logic-final')
    assert len(a['questions'])==36
    result=client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':_answers_from_private_bank('logic-final')}).json()['attempt']
    assert result['passed'] and result['total_points']==36
    overview=client.get('/api/assessments/overview').json()
    assert overview['logic_final_passed'] is True
    assert overview['course_completion']=='not_awarded_until_capstone_is_assessed'
    assert overview['mastered_logic_chapters']==[]


def test_mastery_requires_studied_and_passing_chapter_test(client):
    a=_start(client)
    client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':_answers_from_private_bank('logic-01-test')}).raise_for_status()
    assert client.get('/api/assessments/overview').json()['mastered_logic_chapters']==[]
    client.post('/api/logic/logic-01/progress',json={'completed':True}).raise_for_status()
    assert client.get('/api/assessments/overview').json()['mastered_logic_chapters']==['logic-01']
    client.post('/api/logic/logic-01/progress',json={'completed':False}).raise_for_status()
    assert client.get('/api/assessments/overview').json()['mastered_logic_chapters']==[]


def test_weak_topics_and_attempt_history(client):
    a=_start(client)
    client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':{}}).raise_for_status()
    data=client.get('/api/assessments/overview').json()
    assert data['submitted_attempt_count']==1
    assert len(data['weak_topics'])>0
    assert all(t['accuracy_percent']==0 for t in data['weak_topics'])
    assert len(client.get('/api/assessments/history').json()['attempts'])==1


def test_database_migration_backup_preserves_old_progress(tmp_path,monkeypatch):
    path=tmp_path/'saved.sqlite3'
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(path))
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE lesson_progress(lesson_id TEXT PRIMARY KEY,completed_at TEXT NOT NULL)')
        db.execute('INSERT INTO lesson_progress VALUES (?,?)',('python-hello','before'))
        db.execute('CREATE TABLE course_lesson_progress(lesson_id TEXT PRIMARY KEY,course_id TEXT NOT NULL,completed_at TEXT NOT NULL)')
        db.execute('INSERT INTO course_lesson_progress VALUES (?,?,?)',('logic-01','logic','before'))
    with TestClient(app) as c:
        assert c.get('/api/assessments').status_code==200
        c.post('/api/assessments/logic-01-quiz/attempts').raise_for_status()
        assert 'python-hello' in c.get('/api/bootstrap').json()['progress']['completed_ids']
        assert 'logic-01' in c.get('/api/logic').json()['studied_ids']
    backups=list(tmp_path.glob('saved.sqlite3.pre-phase3-3-*.bak'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as saved:
        assert saved.execute('SELECT lesson_id FROM lesson_progress').fetchone()[0]=='python-hello'
        assert saved.execute('SELECT lesson_id FROM course_lesson_progress').fetchone()[0]=='logic-01'
        assert saved.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='assessment_attempts'").fetchone()[0]==0
    with TestClient(app) as c:
        assert len(c.get('/api/assessments/history').json()['attempts'])==0
    assert len(list(tmp_path.glob('saved.sqlite3.pre-phase3-3-*.bak')))==1


def test_no_third_party_ai_required_for_scoring(client,monkeypatch):
    import backend.app.ollama_client as ollama
    monkeypatch.setattr(ollama,'chat',lambda **kw: (_ for _ in ()).throw(RuntimeError('AI must not be used')))
    a=_start(client)
    assert client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':_answers_from_private_bank('logic-01-test')}).status_code==200
