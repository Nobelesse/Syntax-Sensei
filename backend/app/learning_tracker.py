"""Offline, authoritative learning activity summary for all published tracks.

Study and mastery come from existing tables; visiting a chapter is NOT completion.
Creates an online SQLite backup before adding the additive visit table.
"""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from threading import Lock

from .database import connect, database_path, completed_lesson_ids
from .content import LESSONS
from . import course_engine, course_progress, logic_foundation, python_curriculum, c_curriculum, cpp_curriculum, java_curriculum, r_curriculum, assessment_bank, assessment_storage

_LOCK = Lock()
_TABLE = 'learning_visits'


def ensure_schema() -> None:
    with _LOCK:
        with connect() as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (_TABLE,)).fetchone():
                return
            source = database_path()
            if source.exists():
                stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                backup = Path(str(source) + f'.pre-phase3-4-live-progress-{stamp}.bak')
                number = 1
                while backup.exists():
                    backup = Path(str(source) + f'.pre-phase3-4-live-progress-{stamp}-{number}.bak')
                    number += 1
                target = sqlite3.connect(str(backup))
                try:
                    db.backup(target)
                except BaseException:
                    target.close()
                    backup.unlink(missing_ok=True)
                    raise
                finally:
                    target.close()
            db.execute('''CREATE TABLE learning_visits (
                course_id TEXT NOT NULL,
                item_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                visited_at TEXT NOT NULL,
                PRIMARY KEY (course_id,item_id,kind)
            )''')
            db.execute('CREATE INDEX idx_learning_visits_recent ON learning_visits(visited_at DESC)')
            db.commit()


def _resolve(course_id: str, item_id: str, kind: str) -> str:
    """Resolve to a trusted lesson title; never trust arbitrary webview display text."""
    if kind == 'chapter' and course_id == 'python':
        chapter = python_curriculum.chapter_by_id(item_id)
        if chapter:
            return str(chapter['title'])
    if kind == 'chapter' and course_id == 'r':
        chapter = r_curriculum.chapter_by_id(item_id)
        if chapter: return str(chapter['title'])
    if kind == 'chapter' and course_id == 'java':
        chapter = java_curriculum.chapter_by_id(item_id)
        if chapter: return str(chapter['title'])
    if kind == 'chapter' and course_id == 'cpp':
        chapter = cpp_curriculum.chapter_by_id(item_id)
        if chapter: return str(chapter['title'])
    if kind == 'chapter' and course_id == 'c':
        chapter = c_curriculum.chapter_by_id(item_id)
        if chapter: return str(chapter['title'])
    if kind == 'chapter' and course_id == 'logic':
        chapter = logic_foundation.chapter_by_id(item_id)
        if chapter:
            return str(chapter['title'])
    if kind == 'legacy' and course_id == 'python':
        entry = next((lesson for lesson in LESSONS if lesson['id'] == item_id), None)
        if entry: return str(entry['title'])
    if kind == 'lesson':
        lesson = course_engine.lesson_by_id(item_id)
        if lesson and lesson['course_id'] == course_id:
            return str(lesson['title'])
    if kind == 'course':
        if course_id == item_id == 'logic':
            return 'Programming Logic Foundation'
        course = course_engine.course_by_id(item_id)
        if course and course['id'] == course_id:
            return str(course['name'])
    if kind == 'assessment':
        assessment = assessment_bank.for_id(item_id)
        if assessment and assessment['course_id'] == course_id:
            return str(assessment['title'])
    raise ValueError('Unknown learning resource; activity was not recorded')


def record_visit(course_id: str, item_id: str, kind: str) -> dict:
    if not all(isinstance(s, str) and 1 <= len(s) <= 80 for s in (course_id, item_id, kind)):
        raise ValueError('Invalid learning activity request')
    title = _resolve(course_id, item_id, kind)
    ensure_schema()
    now = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute('''INSERT INTO learning_visits(course_id,item_id,kind,title,visited_at)
                      VALUES (?,?,?,?,?) ON CONFLICT(course_id,item_id,kind) DO UPDATE SET
                      title=excluded.title, visited_at=excluded.visited_at''',
                   (course_id, item_id, kind, title, now))
        db.commit()
    return {'course_id': course_id, 'item_id': item_id, 'kind': kind, 'title': title, 'visited_at': now}


def summary() -> dict:
    """Read actual SQLite learner state; do not imply chapter completion from a visit."""
    ensure_schema()
    with connect() as db:
        visits = [dict(row) for row in db.execute('''SELECT course_id,item_id,kind,title,visited_at
                                                      FROM learning_visits ORDER BY visited_at DESC LIMIT 12''')]
        counts = {str(row['course_id']): int(row['n']) for row in db.execute(
            'SELECT course_id,COUNT(*) AS n FROM course_lesson_progress GROUP BY course_id')}
    overview = assessment_storage.overview()
    legacy_completed = len(completed_lesson_ids())
    logic_studied = len([i for i in course_progress.completed_ids('logic') if logic_foundation.chapter_by_id(i)])
    python_studied = len([i for i in course_progress.completed_ids('python') if python_curriculum.chapter_by_id(i)])
    c_studied = len([i for i in course_progress.completed_ids('c') if c_curriculum.chapter_by_id(i)])
    cpp_studied = len([i for i in course_progress.completed_ids('cpp') if cpp_curriculum.chapter_by_id(i)])
    java_studied = len([i for i in course_progress.completed_ids('java') if java_curriculum.chapter_by_id(i)])
    r_studied = len([i for i in course_progress.completed_ids('r') if r_curriculum.chapter_by_id(i)])
    python_mastered = len(overview['mastered_python_chapters'])
    c_mastered = len(overview['mastered_c_chapters'])
    cpp_mastered = len(overview['mastered_cpp_chapters'])
    java_mastered = len(overview['mastered_java_chapters'])
    r_mastered = len(overview['mastered_r_chapters'])
    logic_mastered = len(overview['mastered_logic_chapters'])
    # Python, C, C++ and Logic have published full chapters; nine other tracks
    # retain separate introductory previews, excluded from published chapter totals.
    tracks = [
        {'id':'python','name':'Python','status':'full_course','available':18,'studied':python_studied,
         'mastered':python_mastered,'planned_chapters':18},
        {'id':'c','name':'C','status':'full_course','available':17,'studied':c_studied,
         'mastered':c_mastered,'planned_chapters':17},
        {'id':'cpp','name':'C++','status':'full_course','available':18,'studied':cpp_studied,
         'mastered':cpp_mastered,'planned_chapters':18},
        {'id':'java','name':'Java','status':'full_course','available':18,'studied':java_studied,
         'mastered':java_mastered,'planned_chapters':18},
        {'id':'r','name':'R','status':'full_course','available':17,'studied':r_studied,
         'mastered':r_mastered,'planned_chapters':17},
        {'id':'logic','name':'Programming Logic','status':'full_course','available':12,'studied':logic_studied,
         'mastered':logic_mastered,'planned_chapters':12},
    ]
    for course in course_engine.courses():
        if course['id'] in ('python','c','cpp','java','r'):
            continue
        tracks.append({'id':course['id'], 'name':course['name'],'status':'introductory_preview',
                       'available':course['lesson_count_available'],
                       'studied':min(counts.get(course['id'],0), course['lesson_count_available']),
                       'mastered':0,'planned_chapters':course['total_chapters']})
    full_available = 100
    full_studied = python_studied + c_studied + cpp_studied + java_studied + r_studied + logic_studied
    intro_studied = sum(t['studied'] for t in tracks if t['status']=='introductory_preview')
    intro_available = sum(t['available'] for t in tracks if t['status']=='introductory_preview')
    assessments_passed = sum(1 for score in overview['best_scores'].values() if score['passed'])
    return {
        'chapters_studied': full_studied, 'chapters_available': full_available,
        'chapters_mastered': python_mastered+c_mastered+cpp_mastered+java_mastered+r_mastered+logic_mastered,
        'study_percent': round(full_studied*100/full_available),
        'intro_lessons_studied': intro_studied,'intro_lessons_available':intro_available,
        'legacy_python_completed':legacy_completed,'legacy_python_total':len(LESSONS),
        'submitted_attempts':overview['submitted_attempt_count'],
        'assessments_passed':assessments_passed,
        'weak_topic_count':len(overview['weak_topics']),
        'tracks':tracks,'recent_visits':visits,'last_visited':visits[0] if visits else None,
        'course_completion_awarded':False,
        'progress_basis':'published_python_c_cpp_java_r_and_logic_chapters_only',
    }
