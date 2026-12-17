"""Validated, tool-independent Phase 3.3 assessment inventory."""
from pathlib import Path
import sys

PROJECT_ROOT=Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0,str(PROJECT_ROOT))

from backend.app import assessment_bank
from collections import Counter

bank={aid:a for aid,a in assessment_bank.catalog().items() if a.get('status')!='reviewed_available'}
# Verify the original 3.3 question banks without rejecting newly published courses.
assert len(bank)==37
assert Counter(x['kind'] for x in bank.values())=={'lesson_quiz':24,'chapter_test':12,'course_final':1}
assert sum(len(x['questions']) for x in bank.values()) == 12*5+12*15+36+12*5
assert len({q['id'] for a in bank.values() for q in a['questions']}) < sum(len(x['questions']) for x in bank.values())  # shared quiz/test item IDs intentionally use identical concept source
for a in bank.values():
    assert len({q['id'] for q in a['questions']})==len(a['questions'])
    assert all(q['explanation'] and q['points']==1 and q['topic'] for q in a['questions'])
    for q in a['questions']:
        if q.get('choices'):
            ids={c['id'] for c in q['choices']}
            assert len(ids)==len(q['choices'])
            if isinstance(q['answer'],list):assert len(q['answer'])==2 and set(q['answer'])<=ids
            else:assert q['answer'] in ids
        elif q['type']=='true_false':assert q['answer'] in ('true','false')
        else:assert isinstance(q['answer'],str) and q['answer'].strip()
        assert 'answer' not in assessment_bank.public_questions(a)[a['questions'].index(q)]
print('PASS: 37 offline assessments — 24 lesson quizzes, 12 chapter tests (15 each), 1 final exam (36 questions).')
