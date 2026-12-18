"""Phase 3.7 Java: complete offline curriculum, safety, persistence, assessments."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import java_curriculum, java_assessments, assessment_bank

@pytest.fixture
def client(monkeypatch,tmp_path):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(tmp_path/'java-test.sqlite3'))
    with TestClient(app) as c:yield c


def test_java_catalog_and_eighteen_detailed_chapters(client):
    r=client.get('/api/java');assert r.status_code==200,r.text
    data=r.json()['course'];assert data['course_id']=='java' and len(data['chapters'])==18
    assert len(data['mini_projects'])==6
    assert sum(x['section_count'] for x in data['chapters'])==90
    assert sum(x['example_count'] for x in data['chapters'])==54
    assert sum(x['exercise_count'] for x in data['chapters'])==54
    for n in range(1,19):
        r=client.get(f'/api/java/java-{n:02d}');assert r.status_code==200,r.text
        ch=r.json()['chapter'];assert len(ch['sections'])==5 and len(ch['examples'])==3 and len(ch['exercises'])==3
        assert all(len(s['body'])>=200 for s in ch['sections'])
        assert all(len(e['expected_output'])>=1 and len(e['line_explanations'])>=3 for e in ch['examples'])
        assert all(e['hint'] and e['reference_solution'] for e in ch['exercises'])


def test_java_concepts_and_security_guards(client):
    assert client.get('/api/java-concept',params={'chapter_id':'java-01','term':'class'}).status_code==200
    assert client.get('/api/java-concept',params={'chapter_id':'java-01','term':'&&'}).status_code==200
    assert client.get('/api/java-concept',params={'chapter_id':'java-01','term':'made up term'}).status_code==404
    assert client.get('/api/java/java-19').status_code==404
    assert client.post('/api/java/java-19/progress',json={'completed':True}).status_code==404
    assert client.post('/api/learning/visits',json={'course_id':'java','item_id':'java-19','kind':'chapter'}).status_code==422


def test_java_progress_tracks_previous_courses_separately(client):
    client.post('/api/python/python-03/progress',json={'completed':True}).raise_for_status()
    client.post('/api/c/c-02/progress',json={'completed':True}).raise_for_status()
    client.post('/api/cpp/cpp-04/progress',json={'completed':True}).raise_for_status()
    client.post('/api/java/java-07/progress',json={'completed':True}).raise_for_status()
    s=client.get('/api/learning/summary').json()
    assert s['chapters_available']>=83 and s['chapters_studied']==4 and s['chapters_mastered']==0
    assert len([t for t in s['tracks'] if t['status']=='full_course'])==6
    assert next(t for t in s['tracks'] if t['id']=='java')['studied']==1
    assert client.get('/api/cpp').json()['course']['studied_ids']==['cpp-04']
    assert client.get('/api/java').json()['course']['studied_ids']==['java-07']
    assert client.post('/api/learning/visits',json={'course_id':'java','item_id':'java-07','kind':'chapter'}).status_code==200
    assert client.get('/api/learning/summary').json()['last_visited']['item_id']=='java-07'
    client.post('/api/java/java-07/progress',json={'completed':False}).raise_for_status()
    assert client.get('/api/learning/summary').json()['chapters_studied']==3


def test_java_assessment_inventory_and_no_answer_leaks(client):
    bank=java_assessments.assessments()
    assert len(bank)==37
    assert len(assessment_bank.catalog())>=183
    catalog=client.get('/api/assessments').json()['assessments']
    assert len(catalog)>=183
    assert sum(a['course_id']=='java' for a in catalog)==38 # legacy preview plus complete course
    for aid,count in [('java-01-quiz',5),('java-18-test',15),('java-final',36)]:
        r=client.get('/api/assessments/'+aid);assert r.status_code==200
        assert r.json()['assessment']['question_count']==count
        attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
        assert len(attempt['questions'])==count
        assert all('answer' not in q and 'explanation' not in q for q in attempt['questions'])


def test_java_mastery_requires_studied_and_passed(client):
    aid='java-01-test';answers={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    submitted=client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':answers})
    assert submitted.status_code==200 and submitted.json()['attempt']['passed'] is True
    assert 'java-01' not in client.get('/api/assessments/overview').json()['mastered_java_chapters']
    assert client.post('/api/java/java-01/progress',json={'completed':True}).status_code==200
    assert 'java-01' in client.get('/api/assessments/overview').json()['mastered_java_chapters']
    assert client.get('/api/learning/summary').json()['chapters_mastered']==1


def test_java_final_retakes_and_no_unearned_capstone(client):
    aid='java-final';answers={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    result=client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':answers})
    assert result.status_code==200 and result.json()['attempt']['earned_points']==36
    overview=client.get('/api/assessments/overview').json()
    assert overview['java_final_passed'] is True
    assert overview['java_capstone_status']=='review_required_not_automatically_graded'
    again=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    assert again['attempt_id']!=attempt['attempt_id']
    assert len(client.get('/api/assessments/history',params={'assessment_id':aid}).json()['attempts'])==1


def test_java_glossary_quality_and_offline_only():
    data=java_curriculum.curriculum();assert data['course_id']=='java'
    terms=data['global_syntax'];assert len(terms)>=40
    assert len({c['term'] for c in terms})==len(terms)
    assert all(len(c['meaning'])>15 and len(c['common_mistake'])>10 for c in terms)
    assert sum(data['capstone']['rubric'].values())==100
    assert 'review' in data['capstone']['evaluation'].lower()


def test_all_assessment_ids_unique_with_earlier_languages():
    bank=assessment_bank.catalog();assert len(bank)==len(set(bank)) and len(bank)>=183
    for course,prefix,chapters in [('python','python',18),('c','c',17),('cpp','cpp',18),('java','java',18)]:
        for n in range(1,chapters+1):
            assert f'{prefix}-{n:02d}-quiz' in bank
            assert f'{prefix}-{n:02d}-test' in bank
        assert prefix+'-final' in bank
