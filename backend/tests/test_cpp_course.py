"""Phase 3.6 C++ API, persistence, safeguards and assessment regression tests."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import assessment_bank, cpp_curriculum

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH',str(tmp_path/'test.sqlite3'))
    with TestClient(app) as c:yield c

def test_all_18_chapters_and_theory(client):
    data=client.get('/api/cpp').json()['course']
    assert data['course_id']=='cpp' and len(data['chapters'])==18
    assert len(data['mini_projects'])==6
    assert sum(c['section_count'] for c in data['chapters'])==90
    assert sum(c['example_count'] for c in data['chapters'])==54
    assert sum(c['exercise_count'] for c in data['chapters'])==54
    for n in range(1,19):
        r=client.get(f'/api/cpp/cpp-{n:02d}')
        assert r.status_code==200
        ch=r.json()['chapter']
        assert len(ch['sections'])==5 and len(ch['examples'])==3 and len(ch['exercises'])==3
        assert all(len(s['body'])>=200 for s in ch['sections'])
        assert all(ex['expected_output'] is not None and len(ex['line_explanations']) for ex in ch['examples'])
        assert all(ex['hint'] and ex['reference_solution'] for ex in ch['exercises'])

def test_cpp_symbols_and_invalid_requests(client):
    assert client.get('/api/cpp-concept',params={'chapter_id':'cpp-01','term':'main'}).status_code==200
    assert client.get('/api/cpp-concept',params={'chapter_id':'cpp-01','term':'&&'}).status_code==200
    assert client.get('/api/cpp-concept',params={'chapter_id':'cpp-01','term':'totally unknown expression'}).status_code==404
    assert client.get('/api/cpp/cpp-19').status_code==404
    assert client.post('/api/cpp/cpp-19/progress',json={'completed':True}).status_code==404
    assert client.post('/api/learning/visits',json={'course_id':'cpp','item_id':'cpp-19','kind':'chapter'}).status_code==422

def test_study_progress_separate_and_live(client):
    client.post('/api/python/python-02/progress',json={'completed':True}).raise_for_status()
    client.post('/api/c/c-04/progress',json={'completed':True}).raise_for_status()
    client.post('/api/logic/logic-01/progress',json={'completed':True}).raise_for_status()
    client.post('/api/cpp/cpp-07/progress',json={'completed':True}).raise_for_status()
    data=client.get('/api/learning/summary').json()
    assert data['chapters_available']==65 and data['chapters_studied']==4
    assert data['chapters_mastered']==0
    assert len([t for t in data['tracks'] if t['status']=='full_course'])==4
    assert next(t for t in data['tracks'] if t['id']=='cpp')['studied']==1
    assert client.get('/api/c').json()['course']['studied_ids']==['c-04']
    assert client.get('/api/python').json()['course']['studied_ids']==['python-02']
    r=client.post('/api/learning/visits',json={'course_id':'cpp','item_id':'cpp-07','kind':'chapter'})
    assert r.status_code==200
    assert client.get('/api/learning/summary').json()['last_visited']['item_id']=='cpp-07'
    client.post('/api/cpp/cpp-07/progress',json={'completed':False}).raise_for_status()
    assert client.get('/api/learning/summary').json()['chapters_studied']==3

def test_37_new_cpp_assessments_do_not_expose_answers(client):
    catalog=client.get('/api/assessments').json()['assessments']
    assert len(catalog)==146
    assert sum(a['course_id']=='cpp' for a in catalog)==38  # 37 new full-course assessments plus existing introductory preview
    for aid,n in [('cpp-01-quiz',5),('cpp-18-test',15),('cpp-final',36)]:
        meta=client.get(f'/api/assessments/{aid}').json()['assessment']
        assert meta['question_count']==n and 'questions' not in meta
        attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
        assert len(attempt['questions'])==n
        assert all('answer' not in q and 'explanation' not in q for q in attempt['questions'])
    assert client.get('/api/assessments/cpp-19-test').status_code==404

def test_cpp_mastery_requires_study_and_pass(client):
    aid='cpp-01-test';correct={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    assert client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':correct}).json()['attempt']['passed']
    assert 'cpp-01' not in client.get('/api/assessments/overview').json()['mastered_cpp_chapters']
    client.post('/api/cpp/cpp-01/progress',json={'completed':True}).raise_for_status()
    overview=client.get('/api/assessments/overview').json()
    assert 'cpp-01' in overview['mastered_cpp_chapters']
    assert overview['course_completion']=='not_awarded_until_capstone_is_assessed'
    assert client.get('/api/learning/summary').json()['chapters_mastered']==1

def test_final_and_retakes_persist_no_capstone_award(client):
    aid='cpp-final';correct={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    scored=client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':correct})
    assert scored.status_code==200 and scored.json()['attempt']['earned_points']==36
    overview=client.get('/api/assessments/overview').json()
    assert overview['cpp_final_passed']
    assert overview['cpp_capstone_status']=='review_required_not_automatically_graded'
    another=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    assert another['attempt_id']!=attempt['attempt_id']
    assert len(client.get('/api/assessments/history',params={'assessment_id':aid}).json()['attempts'])==1

def test_glossary_review_and_no_automatic_completion():
    data=cpp_curriculum.curriculum()
    globals=data['global_syntax']
    assert len(globals)>=70 and len({g['term'] for g in globals})==len(globals)
    for item in globals:
        assert len(item['meaning'])>20 and len(item['why'])>10 and len(item['common_mistake'])>10
    assert 'independently' in data['capstone']['evaluation'] or 'human' in data['capstone']['evaluation']
