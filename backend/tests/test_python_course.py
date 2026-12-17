"""Phase 3.4 new Python curriculum, assessment and backward-compatibility checks."""
import sqlite3
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app import python_curriculum, assessment_bank

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(tmp_path/'progress.sqlite3'))
    with TestClient(app) as c:
        yield c


def test_eighteen_chapters_and_full_rich_content(client):
    data=client.get('/api/python').json()['course']
    assert data['course_id']=='python'
    assert len(data['chapters'])==18
    assert data['studied_ids']==[]
    for i in range(1,19):
        response=client.get(f'/api/python/python-{i:02d}')
        assert response.status_code==200
        chapter=response.json()['chapter']
        assert chapter['id']==f'python-{i:02d}'
        assert len(chapter['sections'])==4
        assert all(len(s['body'].split())>=40 for s in chapter['sections'])
        assert len(chapter['examples'])==3 and len(chapter['exercises'])==3
        assert {e['difficulty'] for e in chapter['exercises']}=={'Beginner','Intermediate','Advanced'}
        assert len(chapter['concepts'])==6
        assert all(e['code'] and e['expected_output'] and e['walkthrough'] for e in chapter['examples'])
        assert all(len(e['line_explanations']) == len([line for line in e['code'].splitlines() if line.strip()]) for e in chapter['examples'])
    assert len(python_curriculum.curriculum()['mini_projects'])==6
    assert python_curriculum.curriculum()['capstone']['rubric']['functionality']==30


def test_reviewer_glossary_and_unknown_concept(client):
    for ch in python_curriculum.curriculum()['chapters']:
        for concept in ch['concepts']:
            response=client.get('/api/python-concept',params={'chapter_id':ch['id'],'term':concept['term']})
            assert response.status_code==200
            assert response.json()['concept']==concept
    assert client.get('/api/python-concept',params={'chapter_id':'python-17','term':'**'}).json()['concept']['name']=='Exponentiation operator'
    assert client.get('/api/python/python-99').status_code==404
    assert client.get('/api/python-concept',params={'chapter_id':'python-01','term':'imaginary'}).status_code==404
    assert client.post('/api/python/python-99/progress',json={'completed':True}).status_code==404


def test_studied_marker_preserves_legacy_and_restarts(tmp_path,monkeypatch):
    path=tmp_path/'progress.sqlite3';monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(path))
    with TestClient(app) as c:
        c.post('/api/lessons/python-hello/progress',json={'completed':True}).raise_for_status()
        c.post('/api/course-lessons/python-intro/progress',json={'completed':True}).raise_for_status()
        assert c.post('/api/python/python-02/progress',json={'completed':True}).status_code==200
        course=c.get('/api/python').json()['course']
        assert course['studied_ids']==['python-02']
    with TestClient(app) as c:
        assert c.get('/api/python').json()['course']['studied_ids']==['python-02']
        assert 'python-intro' in c.get('/api/courses/python').json()['completed_ids']
        assert 'python-hello' in c.get('/api/bootstrap').json()['progress']['completed_ids']
        c.post('/api/python/python-02/progress',json={'completed':False}).raise_for_status()
        assert c.get('/api/python').json()['course']['studied_ids']==[]


def test_python_assessments_37_and_no_solution_leaks(client):
    assessments=client.get('/api/assessments').json()['assessments']
    py=[a for a in assessments if a['course_id']=='python' and a['status']=='reviewed_available']
    assert len(py)==37
    assert sum(a['kind']=='chapter_test' for a in py)==18
    assert sum(a['kind']=='lesson_quiz' for a in py)==18
    assert sum(a['kind']=='course_final' for a in py)==1
    assert all('questions' not in a for a in py)
    for aid,expected in [('python-01-quiz',5),('python-01-test',15),('python-final',36)]:
        response=client.post(f'/api/assessments/{aid}/attempts')
        assert response.status_code==201,response.text
        questions=response.json()['attempt']['questions']
        assert len(questions)==expected
        assert all('answer' not in q and 'explanation' not in q for q in questions)


def test_python_scoring_and_mastery_require_both_study_and_pass(client):
    bank=assessment_bank.for_id('python-01-test')
    a=client.post('/api/assessments/python-01-test/attempts').json()['attempt']
    answers={q['id']:q['answer'] for q in bank['questions']}
    response=client.post(f"/api/attempts/{a['attempt_id']}/submit",json={'answers':answers})
    assert response.status_code==200,response.text
    attempt=response.json()['attempt']
    assert attempt['earned_points']==15 and attempt['passed'] is True
    overview=client.get('/api/assessments/overview').json()
    assert 'python-01' not in overview['mastered_python_chapters']
    client.post('/api/python/python-01/progress',json={'completed':True}).raise_for_status()
    overview=client.get('/api/assessments/overview').json()
    assert 'python-01' in overview['mastered_python_chapters']
    assert overview['python_capstone_status']=='review_required_not_automatically_graded'
    assert overview['course_completion']=='not_awarded_until_capstone_is_assessed'


def test_python_final_pass_does_not_claim_capstone(client):
    exam=assessment_bank.for_id('python-final')
    started=client.post('/api/assessments/python-final/attempts').json()['attempt']
    answers={q['id']:q['answer'] for q in exam['questions']}
    result=client.post(f"/api/attempts/{started['attempt_id']}/submit",json={'answers':answers})
    assert result.status_code==200
    assert result.json()['attempt']['passed'] is True
    overview=client.get('/api/assessments/overview').json()
    assert overview['python_final_passed'] is True
    assert overview['course_completion']=='not_awarded_until_capstone_is_assessed'


def test_resubmission_prohibited_and_history_preserved(client):
    start=client.post('/api/assessments/python-03-quiz/attempts').json()['attempt']
    aid=start['attempt_id']
    response=client.post(f'/api/attempts/{aid}/submit',json={'answers':{}})
    assert response.status_code==200 and response.json()['attempt']['passed'] is False
    assert client.post(f'/api/attempts/{aid}/submit',json={'answers':{}}).status_code==409
    another=client.post('/api/assessments/python-03-quiz/attempts').json()['attempt']
    assert another['attempt_id']!=aid
    history=client.get('/api/assessments/history',params={'assessment_id':'python-03-quiz'}).json()['attempts']
    assert len(history)==1


def test_saved_scores_and_older_logic_assessments_survive(client):
    logic=client.post('/api/assessments/logic-01-quiz/attempts').json()['attempt']
    assert len(logic['questions'])==5
    client.post(f"/api/attempts/{logic['attempt_id']}/submit",json={'answers':{}}).raise_for_status()
    start=client.post('/api/assessments/python-18-test/attempts').json()['attempt']
    client.post(f"/api/attempts/{start['attempt_id']}/submit",json={'answers':{}}).raise_for_status()
    results=client.get('/api/assessments/history').json()['attempts']
    assert {x['course_id'] for x in results}=={'logic','python'}
