"""Phase 3.8 — reviewed offline R learning, assessment safety and preservation."""
import json
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import r_curriculum, r_assessments, assessment_bank, course_progress

@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv('SYNTAX_SENSEI_DB_PATH', str(tmp_path / 'isolated-r.sqlite3'))
    with TestClient(app) as c:
        yield c


def test_r_17_chapter_course_catalog_matches_approved_titles(client):
    resp = client.get('/api/r')
    assert resp.status_code == 200, resp.text
    published = resp.json()['course']
    approved = next(course for course in json.loads(r_curriculum.CONTENT_PATH.parent.joinpath('catalog.json').read_text())['courses'] if course['id'] == 'r')
    assert [x['title'] for x in published['chapters']] == [x['title'] for x in approved['chapters']]
    assert len(published['chapters']) == 17 and len(published['mini_projects']) == 6
    assert sum(ch['section_count'] for ch in published['chapters']) == 85
    assert sum(ch['example_count'] for ch in published['chapters']) == 51
    assert sum(ch['exercise_count'] for ch in published['chapters']) == 51
    for i in range(1, 18):
        chapter = client.get(f'/api/r/r-{i:02d}').json()['chapter']
        assert len(chapter['sections']) == 5
        assert len(chapter['examples']) == 3
        assert len(chapter['exercises']) == 3
        assert len(chapter['concepts']) == 6
        assert all(len(sec['body']) > 300 for sec in chapter['sections'])


def test_r_reviewed_symbols_unknown_names_and_bounds(client):
    assert client.get('/api/r-concept', params={'chapter_id': 'r-02', 'term': '<-'}).status_code == 200
    assert client.get('/api/r-concept', params={'chapter_id': 'r-08', 'term': 'is.na'}).status_code == 200
    assert client.get('/api/r-concept', params={'chapter_id': 'r-08', 'term': 'madeup-symbol'}).status_code == 404
    assert client.get('/api/r/r-00').status_code == 404
    assert client.get('/api/r/r-18').status_code == 404
    assert client.post('/api/r/r-18/progress', json={'completed': True}).status_code == 404
    assert client.post('/api/learning/visits',json={'course_id':'r','item_id':'r-18','kind':'chapter'}).status_code == 422


def test_r_study_does_not_erase_python_cpp_java_c_logic_and_intro_records(client):
    client.post('/api/python/python-02/progress', json={'completed':True}).raise_for_status()
    client.post('/api/c/c-03/progress', json={'completed':True}).raise_for_status()
    client.post('/api/cpp/cpp-04/progress', json={'completed':True}).raise_for_status()
    client.post('/api/java/java-05/progress', json={'completed':True}).raise_for_status()
    client.post('/api/logic/logic-06/progress', json={'completed':True}).raise_for_status()
    client.post('/api/r/r-07/progress', json={'completed':True}).raise_for_status()
    summary = client.get('/api/learning/summary').json()
    assert summary['chapters_available'] == 100 and summary['chapters_studied'] == 6
    assert len([x for x in summary['tracks'] if x['status']=='full_course']) == 6
    assert len([x for x in summary['tracks'] if x['status']=='introductory_preview']) == 7
    assert next(x for x in summary['tracks'] if x['id']=='r')['studied'] == 1
    assert client.get('/api/python').status_code == 200
    assert client.get('/api/java').json()['course']['studied_ids']==['java-05']
    assert client.get('/api/r').json()['course']['studied_ids']==['r-07']
    visit=client.post('/api/learning/visits',json={'course_id':'r','item_id':'r-07','kind':'chapter'})
    assert visit.status_code == 200
    assert client.get('/api/learning/summary').json()['last_visited']['item_id']=='r-07'
    client.post('/api/r/r-07/progress',json={'completed':False}).raise_for_status()
    assert client.get('/api/learning/summary').json()['chapters_studied']==5


def test_r_assessments_scoped_and_no_answers_exposed(client):
    bank = r_assessments.assessments()
    assert len(bank)==35
    catalog = client.get('/api/assessments').json()['assessments']
    assert len(catalog) == 218
    assert sum(x['course_id']=='r' for x in catalog)==36 # 35 full + historical intro preview
    for aid, size in [('r-01-quiz',5),('r-07-test',15),('r-final',34)]:
        resp=client.get('/api/assessments/'+aid)
        assert resp.status_code==200
        assert resp.json()['assessment']['question_count']==size
        attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
        assert len(attempt['questions'])==size
        assert all('answer' not in q and 'explanation' not in q for q in attempt['questions'])


def test_r_mastery_requires_study_and_passing_chapter_test(client):
    aid='r-01-test'
    answers={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    submitted=client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':answers})
    assert submitted.status_code==200 and submitted.json()['attempt']['passed'] is True
    assert 'r-01' not in client.get('/api/assessments/overview').json()['mastered_r_chapters']
    client.post('/api/r/r-01/progress',json={'completed':True}).raise_for_status()
    assert 'r-01' in client.get('/api/assessments/overview').json()['mastered_r_chapters']
    assert client.get('/api/learning/summary').json()['chapters_mastered'] == 1


def test_r_final_does_not_award_project_completion_and_allows_retakes(client):
    aid='r-final';answers={q['id']:q['answer'] for q in assessment_bank.for_id(aid)['questions']}
    attempt=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    submitted=client.post(f'/api/attempts/{attempt["attempt_id"]}/submit',json={'answers':answers})
    assert submitted.status_code==200 and submitted.json()['attempt']['earned_points']==34
    overview=client.get('/api/assessments/overview').json()
    assert overview['r_final_passed'] is True
    assert overview['r_capstone_status']=='review_required_not_automatically_graded'
    assert overview['course_completion']=='not_awarded_until_capstone_is_assessed'
    again=client.post(f'/api/assessments/{aid}/attempts').json()['attempt']
    assert again['attempt_id']!=attempt['attempt_id']


def test_r_course_remains_offline_and_does_not_execute_student_scripts():
    d=r_curriculum.curriculum()
    assert len(d['global_syntax'])>=60
    assert len({x['term'].casefold() for x in d['global_syntax']})==len(d['global_syntax'])
    assert sum(d['capstone']['rubric'].values())==100
    assert all(not any(token in e['code'] for token in ('install.packages','download.file','system(','system2('))
               for c in d['chapters'] for e in c['examples'])
    assert all(x['status']=='reviewed_available' for x in d['chapters'])


def test_legacy_question_banks_coexist_and_final_is_distinct():
    bank=assessment_bank.catalog()
    assert len(bank)==len(set(bank))==218
    for name,n in [('python',18),('c',17),('cpp',18),('java',18),('r',17)]:
        for i in range(1,n+1):
            assert f'{name}-{i:02d}-quiz' in bank
            assert f'{name}-{i:02d}-test' in bank
        assert f'{name}-final' in bank
    assert all(bank[k]['status']=='reviewed_available' for k in r_assessments.assessments())
