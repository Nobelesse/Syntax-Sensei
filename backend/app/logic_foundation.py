"""Offline, reviewed Phase 3.2 Programming Logic Foundation.

This is separate from Phase 3.1's 12-track preview catalog so existing
course IDs, responses and data remain stable. No Ollama or network required.
"""
import json
from functools import lru_cache
from pathlib import Path

CONTENT_FILE = Path(__file__).resolve().parents[1] / 'curriculum' / 'logic_foundation.json'


@lru_cache(maxsize=1)
def curriculum() -> dict:
    data = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    if data.get('schema_version') != 1 or data.get('course_id') != 'logic':
        raise ValueError('Unsupported programming logic curriculum version')
    chapters = data.get('chapters')
    if not isinstance(chapters, list) or len(chapters) != 12:
        raise ValueError('Exactly 12 reviewed logic chapters are required')
    expected_ids = [f'logic-{i:02d}' for i in range(1, 13)]
    if [c.get('id') for c in chapters] != expected_ids:
        raise ValueError('Missing, reordered or duplicate logic chapter IDs')
    if any(not isinstance(c.get('sections'), list) or len(c['sections']) < 4
           or len(c.get('examples', [])) < 2 or len(c.get('exercises', [])) < 3
           or len(c.get('concepts', [])) < 6 for c in chapters):
        raise ValueError('Incomplete logic chapter content')
    return data


def index() -> dict:
    data = curriculum()
    return {
        'id': data['course_id'], 'title': data['title'],
        'description': data['description'], 'release': data['release'],
        'no_ollama_required': data['no_ollama_required'],
        'completion_policy': data['course_completion'],
        'chapters': [{
            'id': c['id'], 'sequence': c['sequence'], 'title': c['title'],
            'focus': c['focus'], 'status': c['status'],
            'sections': len(c['sections']), 'examples': len(c['examples']),
            'exercises': len(c['exercises']), 'concepts': len(c['concepts'])
        } for c in data['chapters']]
    }


def chapter_by_id(chapter_id: str) -> dict | None:
    return next((c for c in curriculum()['chapters'] if c['id'] == chapter_id), None)


def concept_by_term(chapter_id: str, term: str) -> dict | None:
    chapter = chapter_by_id(chapter_id)
    if not chapter:
        return None
    normalized = term.strip().casefold()
    return next((c for c in chapter['concepts'] if c['term'].casefold() == normalized), None)
