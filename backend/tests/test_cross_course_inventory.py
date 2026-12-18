"""Cross-course bank integration regression: do not freeze global totals.

Adding a new language must never break the Python/Logic legacy inventory.
"""
from backend.app import assessment_bank, python_assessments, c_assessments, cpp_assessments, java_assessments


def test_published_courses_coexist_without_replacing_previous_banks():
    published = assessment_bank.catalog()
    python = python_assessments.assessments()
    c = c_assessments.assessments()
    cpp=cpp_assessments.assessments()
    java=java_assessments.assessments()
    assert len(cpp)==37
    assert len(java)==37
    assert set(java).isdisjoint(set(python)|set(c)|set(cpp))
    assert len(python) == 37
    assert len(c) == 35
    assert set(python).isdisjoint(set(c)) and set(cpp).isdisjoint(set(c)) and set(cpp).isdisjoint(set(python))
    assert all(published.get(aid) == item for aid, item in python.items())
    assert all(published.get(aid) == item for aid, item in c.items())
    assert all(published.get(aid)==item for aid,item in cpp.items())
    assert all(published.get(aid)==item for aid,item in java.items())
    assert sum(a['course_id'] == 'python' and a['status'] == 'reviewed_available'
               for a in published.values()) == 37
    assert sum(a['course_id'] == 'c' and a['status'] == 'reviewed_available'
               for a in published.values()) == 35
    assert sum(a['course_id']=='cpp' and a['status']=='reviewed_available' for a in published.values())==37
    assert len({aid for aid, item in published.items() if item.get('status') not in ('reviewed_available',)}) == 37
    assert len(published)>=183
