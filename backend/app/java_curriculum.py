"""Java 17+ curriculum and reviewed, context-aware Java symbol glossary."""
from functools import lru_cache
import json
from pathlib import Path
from . import course_progress
CONTENT_PATH = Path(__file__).resolve().parent.parent / 'curriculum' / 'java_course.json'

@lru_cache(maxsize=1)
def curriculum() -> dict:
    source = json.loads(CONTENT_PATH.read_text(encoding='utf-8'))
    if source.get('schema_version') != 1 or source.get('course_id') != 'java':
        raise ValueError('Unexpected Java curriculum schema')
    chapters = source.get('chapters', [])
    if len(chapters) != 18 or len({c['id'] for c in chapters}) != 18:
        raise ValueError('Expected 18 unique Java chapters')
    for number, chapter in enumerate(chapters, 1):
        if chapter['id'] != f'java-{number:02d}':
            raise ValueError('Unstable Java chapter identifier')
        if len(chapter['sections']) != 5 or len(chapter['examples']) != 3:
            raise ValueError('Incomplete theory or examples')
        if len(chapter['exercises']) != 3 or len(chapter['concepts']) < 6:
            raise ValueError('Incomplete exercises or glossary')
    return source


def chapter_by_id(chapter_id: str) -> dict | None:
    return next((chapter for chapter in curriculum()['chapters'] if chapter['id'] == chapter_id), None)


def index() -> dict:
    course = curriculum()
    return {'course_id': 'java', 'title': course['title'], 'edition': course['edition'],
            'chapters': [{'id': c['id'], 'title': c['title'], 'sequence': c['sequence'],
                          'level': c['level'], 'objectives': c['outcomes'],
                          'section_count': len(c['sections']), 'example_count': len(c['examples']),
                          'exercise_count': len(c['exercises']), 'status': 'reviewed_available'}
                         for c in course['chapters']],
            'capstone': course['capstone'], 'mini_projects': course['mini_projects'],
            'assessment_policy': course['assessment_policy'],
            'completion_policy': course['progress_policy'],
            'studied_ids': [x for x in course_progress.completed_ids('java') if chapter_by_id(x)]}


def concept_for(chapter_id: str, term: str) -> dict | None:
    chapter = chapter_by_id(chapter_id)
    if not chapter:
        return None
    requested = term.strip().casefold()
    local = next((c for c in chapter['concepts'] if c['term'].casefold() == requested), None)
    if local is not None:
        return local
    for index, item in enumerate(curriculum()['global_syntax'], 1):
        if item['term'].casefold() == requested:
            return {'id': f'{chapter_id}-global-{index}', **item}
    return None
