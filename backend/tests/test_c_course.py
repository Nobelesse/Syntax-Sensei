"""Milestone 3.5 API, assessment, course-progress and backward compatibility tests."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import assessment_bank, c_curriculum

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(tmp_path/'test.sqlite3'))
    with TestClient(app) as c:
        yield c


def test_all_seventeen_chapters_and_content(client):
    data=client.get('/api/c').json()['course']
    assert data['course_id']=='c' and len(data['chapters'])==17
    assert len(data['mini_projects'])==5
    assert sum(x['section_count'] for x in data['chapters'])==85
    assert sum(x['example_count'] for x in data['chapters'])==51
    assert sum(x['exercise_count'] for x in data['chapters'])==51
    for number in range(1,18):
        r=client.get(f'/api/c/c-{number:02d}')
        assert r.status_code==200
        ch=r.json()['chapter'];assert len(ch['sections'])==5 and len(ch['examples'])==3
        assert len(ch['concepts'])>=6 and len(ch['exercises'])==3
        assert all(ex['expected_output'] is not None and len(ex['line_explanations']) for ex in ch['examples'])
        assert all(e['reference_solution'] and e['hint'] for e in ch['exercises'])


def test_real_contextual_symbols_and_invalid_requests(client):
    assert client.get('/api/c-concept',params={'chapter_id':'c-08','term':'*'}).json()['concept']['name'].startswith('Asterisk')
    assert client.get('/api/c-concept',params={'chapter_id':'c-08','term':'int *p'}).json()['concept']['meaning']
    assert client.get('/api/c-concept',params={'chapter_id':'c-01','term':'unreviewed nonsense'}).status_code==404
    assert client.get('/api/c/c-18').status_code==404
    assert client.post('/api/c/c-18/progress',json={'completed':True}).status_code==404
    assert client.post('/api/learning/visits',json={'course_id':'c','item_id':'c-18','kind':'chapter'}).status_code==422


def test_previous_study_data_separate_and_live_progress(client):
    client.post('/api/python/python-02/progress',json={'completed':True}).raise_for_status()
    client.post('/api/logic/logic-01/progress',json={'completed':True}).raise_for_status()
    client.post('/api/c/c-04/progress',json={'completed':True}).raise_for_status()
    s=client.get('/api/learning/summary').json()
    assert s['chapters_available']>=83 and s['chapters_studied']==3
    assert s['progress_basis']=='published_python_c_cpp_java_r_and_logic_chapters_only'
    assert s['chapters_mastered']==0
    assert [t for t in s['tracks'] if t['status']=='full_course'].__len__()==6
    assert [t for t in s['tracks'] if t['id']=='c'][0]['studied']==1
    assert client.get('/api/python').json()['course']['studied_ids']==['python-02']
    client.post('/api/c/c-04/progress',json={'completed':False}).raise_for_status()
    assert client.get('/api/learning/summary').json()['chapters_studied']==2


def test_assessments_complete_and_no_answer_exposure(client):
    full=client.get('/api/assessments').json()['assessments']
    assert len(full)>=183
    c_assess=[a for a in full if a['course_id']=='c' and a['status']=='reviewed_available']
    assert len(c_assess)==35
    for aid,count in [('c-01-quiz',5),('c-01-test',15),('c-final',34)]:
        m=client.get(f'/api/assessments/{aid}').json()['assessment']
        assert m['question_count']==count and 'questions' not in m
        started=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
        assert len(started['questions'])==count
        assert all('answer' not in q and 'explanation' not in q for q in started['questions'])
    assert client.get('/api/assessments/c-18-test').status_code==404


def test_c_study_and_chapter_test_require_both_for_mastery(client):
    aid='c-01-test'; source=assessment_bank.for_id(aid)
    started=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    answers={q['id']:q['answer'] for q in source['questions']}
    submitted=client.post(f'/api/attempts/{started["attempt_id"]}/submit',json={'answers':answers})
    assert submitted.status_code==200 and submitted.json()['attempt']['passed']
    assert 'c-01' not in client.get('/api/assessments/overview').json()['mastered_c_chapters']
    client.post('/api/c/c-01/progress',json={'completed':True}).raise_for_status()
    assert 'c-01' in client.get('/api/assessments/overview').json()['mastered_c_chapters']
    assert client.get('/api/learning/summary').json()['chapters_mastered']==1
    assert client.get('/api/assessments/overview').json()['course_completion']=='not_awarded_until_capstone_is_assessed'


def test_final_retakes_and_scores_persist(client):
    aid='c-final'; questions=assessment_bank.for_id(aid)['questions']
    expected={q['id']:q['answer'] for q in questions}
    started=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    result=client.post(f'/api/attempts/{started["attempt_id"]}/submit',json={'answers':expected})
    assert result.status_code==200 and result.json()['attempt']['earned_points']==34
    assert client.get('/api/assessments/overview').json()['c_final_passed']
    assert client.get('/api/assessments/overview').json()['c_capstone_status']=='review_required_not_automatically_graded'
    retake=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    assert retake['attempt_id']!=started['attempt_id']
    assert len(client.get('/api/assessments/history',params={'assessment_id':aid}).json()['attempts'])==1


def test_global_glossary_is_explicit_and_no_duplicate_terms():
    contents=c_curriculum.curriculum()
    terms=contents['global_syntax']
    assert len(terms)>=80 and len({g['term'] for g in terms})==len(terms)
    for g in terms:
        assert len(g['meaning'])>25 and len(g['why'])>10 and len(g['common_mistake'])>10
