"""Phase 3.1 read-only, bundled curriculum index and reviewed glossary.

No AI calls or network access. Full courses are planned, not misrepresented as ready.
"""
import json
from functools import lru_cache
from pathlib import Path

CATALOG_FILE = Path(__file__).resolve().parents[1] / 'curriculum' / 'catalog.json'


@lru_cache(maxsize=1)
def catalog() -> dict:
    data = json.loads(CATALOG_FILE.read_text(encoding='utf-8'))
    assert data['schema_version'] == 1
    assert len(data['courses']) == 12
    assert len({c['id'] for c in data['courses']}) == 12
    assert len({lesson['id'] for lesson in data['lessons']}) == len(data['lessons'])
    assert sum(len(c['chapters']) for c in data['courses']) == 220
    return data


def courses() -> list[dict]:
    return [
        {key: value for key, value in course.items() if key != 'chapters'}
        for course in catalog()['courses']
    ]


def course_by_id(course_id: str) -> dict | None:
    return next((c for c in catalog()['courses'] if c['id'] == course_id), None)


def lesson_by_id(lesson_id: str) -> dict | None:
    return next((l for l in catalog()['lessons'] if l['id'] == lesson_id), None)


def concept_by_term(course_id: str, term: str) -> dict | None:
    # Do not claim a generic AI explanation is a reviewed definition.
    entries = catalog()['concepts'].get(course_id, {})
    normalized = term.strip()
    result = entries.get(normalized)
    if result:
        return result
    return next((x for k, x in entries.items() if k.casefold() == normalized.casefold()), None)


def concepts_for_lesson(lesson: dict) -> list[dict]:
    entries = catalog()['concepts'].get(lesson['course_id'], {})
    return [entries[term] for term in lesson['concept_ids'] if term in entries]
