"""Additive Phase 3.3 SQLite attempts with pre-migration online backup.

All original tables and progress remain untouched. Historic attempt snapshots are
immutable and use their own version, so future curriculum edits cannot rescore them.
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3
from threading import Lock
from uuid import uuid4

from .database import connect, database_path
from . import assessment_bank, course_progress

_MIGRATION_LOCK = Lock()
_TABLE = 'assessment_attempts'


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_schema() -> None:
    with _MIGRATION_LOCK:
        with connect() as db:
            exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (_TABLE,)).fetchone()
            if exists:
                return
            source = database_path()
            # Consistent SQLite online backup BEFORE any 3.3 schema write.
            if source.exists():
                stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                backup = Path(str(source) + f'.pre-phase3-3-{stamp}.bak')
                n = 1
                while backup.exists():
                    backup = Path(str(source) + f'.pre-phase3-3-{stamp}-{n}.bak')
                    n += 1
                target = sqlite3.connect(str(backup))
                try:
                    db.backup(target)
                except BaseException:
                    target.close()
                    backup.unlink(missing_ok=True)
                    raise
                finally:
                    target.close()
            db.execute('''CREATE TABLE IF NOT EXISTS assessment_attempts (
                attempt_id TEXT PRIMARY KEY,
                assessment_id TEXT NOT NULL,
                course_id TEXT NOT NULL,
                chapter_id TEXT,
                kind TEXT NOT NULL,
                bank_version INTEGER NOT NULL,
                snapshot_json TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('in_progress', 'submitted')),
                started_at TEXT NOT NULL,
                submitted_at TEXT,
                answers_json TEXT,
                review_json TEXT,
                earned_points INTEGER,
                total_points INTEGER,
                passed INTEGER CHECK(passed IN (0,1))
            )''')
            db.execute('CREATE INDEX IF NOT EXISTS idx_assessment_attempt_history ON '
                       'assessment_attempts(assessment_id,started_at)')
            db.execute('CREATE INDEX IF NOT EXISTS idx_assessment_attempt_mastery ON '
                       'assessment_attempts(course_id,chapter_id,status,passed)')
            db.commit()


def _public(row: sqlite3.Row, *, include_questions: bool = False) -> dict:
    data = {key: row[key] for key in ['attempt_id', 'assessment_id', 'course_id', 'chapter_id',
                                      'kind', 'bank_version', 'status', 'started_at',
                                      'submitted_at', 'earned_points', 'total_points']}
    data['passed'] = None if row['passed'] is None else bool(row['passed'])
    if include_questions:
        snapshot = json.loads(row['snapshot_json'])
        data['title'] = snapshot['title']
        data['passing_percent'] = snapshot['passing_percent']
        data['questions'] = assessment_bank.public_questions(snapshot)
    if row['status'] == 'submitted':
        data['review'] = json.loads(row['review_json'])
    return data


def start_attempt(assessment_id: str) -> dict:
    assessment = assessment_bank.for_id(assessment_id)
    if not assessment:
        raise LookupError('Unknown or unpublished assessment')
    ensure_schema()
    attempt_id = uuid4().hex
    with connect() as db:
        db.execute('''INSERT INTO assessment_attempts
            (attempt_id,assessment_id,course_id,chapter_id,kind,bank_version,
             snapshot_json,status,started_at)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (attempt_id, assessment_id, assessment['course_id'], assessment['chapter_id'],
             assessment['kind'], assessment['version'],
             json.dumps(assessment, ensure_ascii=False), 'in_progress', _now()))
        db.commit()
    return get_attempt(attempt_id)


def get_attempt(attempt_id: str) -> dict:
    ensure_schema()
    with connect() as db:
        row = db.execute('SELECT * FROM assessment_attempts WHERE attempt_id=?', (attempt_id,)).fetchone()
    if row is None:
        raise LookupError('Unknown assessment attempt')
    return _public(row, include_questions=True)


def _normalize(value: str) -> str:
    return ' '.join(value.strip().casefold().split())


def _grade(question: dict, value: object) -> bool:
    if value is None:
        return False
    kind = question['type']
    if kind == 'multiple_choice':
        return isinstance(value, list) and set(value) == set(question['answer'])
    if kind in ('fill_blank', 'predict_output'):
        return isinstance(value, str) and _normalize(value) == _normalize(str(question['answer']))
    return isinstance(value, str) and value == question['answer']


def _validate_answers(snapshot: dict, answers: dict) -> None:
    question_map = {q['id']: q for q in snapshot['questions']}
    if len(answers) > len(question_map):
        raise ValueError('Too many answers supplied')
    for qid, answer in answers.items():
        if qid not in question_map:
            raise ValueError('Answer references an unknown question')
        question = question_map[qid]
        options = {o['id'] for o in question.get('choices', [])}
        if question['type'] == 'multiple_choice':
            if not isinstance(answer, list) or len(answer) > len(options) or len(answer) != len(set(answer)):
                raise ValueError('Invalid multiple-choice answer')
            if not all(isinstance(x, str) and x in options for x in answer):
                raise ValueError('Invalid multiple-choice options')
        elif not isinstance(answer, str) or len(answer) > 1200:
            raise ValueError('Answer must be text of at most 1200 characters')
        elif options and answer not in options:
            raise ValueError('Unknown choice selected')
        elif question['type'] == 'true_false' and answer not in ('true', 'false'):
            raise ValueError('True/false answer must be true or false')


def submit_attempt(attempt_id: str, answers: dict) -> dict:
    ensure_schema()
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT * FROM assessment_attempts WHERE attempt_id=?', (attempt_id,)).fetchone()
        if row is None:
            raise LookupError('Unknown assessment attempt')
        if row['status'] == 'submitted':
            raise RuntimeError('Attempt was already submitted. Start a new attempt to retake.')
        snapshot = json.loads(row['snapshot_json'])
        _validate_answers(snapshot, answers)
        review = []
        earned = 0
        for q in snapshot['questions']:
            chosen = answers.get(q['id'])
            correct = _grade(q, chosen)
            earned += int(correct) * q['points']
            review.append({'question_id': q['id'], 'topic': q['topic'], 'prompt': q['prompt'],
                           'type': q['type'], 'chosen': chosen, 'correct': correct,
                           'correct_answer': q['answer'], 'explanation': q['explanation'],
                           'choices': q.get('choices', []), 'points': q['points']})
        total = sum(q['points'] for q in snapshot['questions'])
        passed = earned * 100 >= snapshot['passing_percent'] * total
        db.execute('''UPDATE assessment_attempts SET status='submitted',
            submitted_at=?,answers_json=?,review_json=?,earned_points=?,total_points=?,passed=?
            WHERE attempt_id=? AND status='in_progress' ''',
            (_now(), json.dumps(answers, ensure_ascii=False), json.dumps(review, ensure_ascii=False),
             earned, total, int(passed), attempt_id))
        db.commit()
    return get_attempt(attempt_id)


def history(assessment_id: str | None = None) -> list[dict]:
    ensure_schema()
    with connect() as db:
        if assessment_id is None:
            rows = db.execute("SELECT * FROM assessment_attempts WHERE status='submitted' ORDER BY submitted_at DESC LIMIT 150").fetchall()
        else:
            rows = db.execute("SELECT * FROM assessment_attempts WHERE status='submitted' AND assessment_id=? ORDER BY submitted_at DESC LIMIT 150", (assessment_id,)).fetchall()
    return [_public(row) for row in rows]


def overview() -> dict:
    ensure_schema()
    with connect() as db:
        rows = db.execute("SELECT * FROM assessment_attempts WHERE status='submitted' ORDER BY submitted_at DESC").fetchall()
    best: dict[str, dict] = {}
    topic_stats: dict[str, dict] = {}
    for row in rows:
        aid = row['assessment_id']
        if aid not in best or (row['earned_points'] or 0) > best[aid]['earned_points']:
            best[aid] = {'attempt_id': row['attempt_id'], 'earned_points': row['earned_points'],
                         'total_points': row['total_points'], 'passed': bool(row['passed'])}
        for answer in json.loads(row['review_json']):
            key = f'{row["course_id"]}: {answer["topic"]}'
            t = topic_stats.setdefault(key, {'topic': key, 'correct': 0, 'attempted': 0})
            t['attempted'] += 1
            t['correct'] += int(answer['correct'])
    weak = [t | {'accuracy_percent': round(100*t['correct']/t['attempted'])}
            for t in topic_stats.values() if t['attempted'] >= 1 and t['correct']*100 < 70*t['attempted']]
    weak.sort(key=lambda t: (t['accuracy_percent'], -t['attempted'], t['topic']))
    studied = set(course_progress.completed_ids('logic'))
    mastered = [f'logic-{i:02d}' for i in range(1, 13)
                if f'logic-{i:02d}' in studied and best.get(f'logic-{i:02d}-test', {}).get('passed', False)]
    python_studied = set(course_progress.completed_ids('python'))
    python_mastered = [f'python-{i:02d}' for i in range(1, 19)
                      if f'python-{i:02d}' in python_studied
                      and best.get(f'python-{i:02d}-test', {}).get('passed', False)]
    c_studied = set(course_progress.completed_ids('c'))
    c_mastered = [f'c-{i:02d}' for i in range(1, 18)
                 if f'c-{i:02d}' in c_studied and best.get(f'c-{i:02d}-test', {}).get('passed', False)]
    cpp_studied = set(course_progress.completed_ids('cpp'))
    cpp_mastered = [f'cpp-{i:02d}' for i in range(1,19)
                    if f'cpp-{i:02d}' in cpp_studied and best.get(f'cpp-{i:02d}-test',{}).get('passed',False)]
    java_studied = set(course_progress.completed_ids('java'))
    java_mastered = [f'java-{i:02d}' for i in range(1, 19)
                     if f'java-{i:02d}' in java_studied
                     and best.get(f'java-{i:02d}-test', {}).get('passed', False)]
    r_studied = set(course_progress.completed_ids('r'))
    r_mastered = [f'r-{i:02d}' for i in range(1, 18)
                 if f'r-{i:02d}' in r_studied and best.get(f'r-{i:02d}-test', {}).get('passed', False)]
    final_passed = bool(best.get('logic-final', {}).get('passed'))
    return {'best_scores': best, 'mastered_logic_chapters': mastered,
            'studied_logic_chapters': sorted(studied), 'weak_topics': weak[:30],
            'submitted_attempt_count': len(rows), 'logic_final_passed': final_passed,
            'mastered_python_chapters': python_mastered, 'studied_python_chapters': sorted(python_studied),
            'python_final_passed': bool(best.get('python-final', {}).get('passed')),
            'mastered_c_chapters': c_mastered, 'studied_c_chapters': sorted(c_studied),
            'c_final_passed': bool(best.get('c-final', {}).get('passed')),
            'c_capstone_status': 'review_required_not_automatically_graded',
            'mastered_cpp_chapters': cpp_mastered, 'studied_cpp_chapters': sorted(cpp_studied),
            'cpp_final_passed': bool(best.get('cpp-final',{}).get('passed')),
            'cpp_capstone_status': 'review_required_not_automatically_graded',
            'mastered_java_chapters': java_mastered, 'studied_java_chapters': sorted(java_studied),
            'java_final_passed': bool(best.get('java-final', {}).get('passed')),
            'java_capstone_status': 'review_required_not_automatically_graded',
            'mastered_r_chapters': r_mastered, 'studied_r_chapters': sorted(r_studied),
            'r_final_passed': bool(best.get('r-final', {}).get('passed')),
            'r_capstone_status': 'review_required_not_automatically_graded',
            'python_capstone_status': 'review_required_not_automatically_graded',
            'course_completion': 'not_awarded_until_capstone_is_assessed'}
