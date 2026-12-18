"""Versioned, deterministic, offline assessment bank derived from reviewed course content.

Four published full curriculum tracks (Logic, Python, C, C++) and twelve separate
introductory previews have offline graded items. Unpublished full courses and
independently reviewed capstones remain unavailable.
No LLM output is used to select correct answers or calculate scores.
"""
from functools import lru_cache
from . import course_engine, logic_foundation, python_assessments, c_assessments, cpp_assessments, java_assessments, r_assessments

VERSION = 1
PASS_PERCENT = 70


def _q(qid: str, kind: str, prompt: str, answer, explanation: str, *,
       choices: list[str] | None = None, topic: str = '', source: str = '') -> dict:
    question = {'id': qid, 'type': kind, 'prompt': prompt, 'answer': answer,
                'explanation': explanation, 'topic': topic, 'source': source, 'points': 1}
    if choices is not None:
        question['choices'] = [{'id': f'opt-{i}', 'text': text} for i, text in enumerate(choices)]
    return question


def _choices_for(items: list[dict], correct_index: int, attr: str) -> tuple[list[str], str]:
    # Rotate other terms to create consistent, distinct, reviewed distractors.
    seen = [items[correct_index][attr]]
    for offset in range(1, len(items)):
        value = items[(correct_index + offset) % len(items)][attr]
        if value not in seen:
            seen.append(value)
        if len(seen) == 4:
            break
    if len(seen) != 4:
        raise ValueError('A multiple-choice question requires four distinct choices')
    shift = correct_index % 4
    options = seen[shift:] + seen[:shift]
    return options, f'opt-{options.index(items[correct_index][attr])}'


def _chapter_questions(chapter: dict) -> list[dict]:
    cid = chapter['id']
    concepts = chapter['concepts']
    questions: list[dict] = []
    for i, concept in enumerate(concepts):
        opts, ans = _choices_for(concepts, i, 'meaning')
        questions.append(_q(f'{cid}-meaning-{i+1}', 'single_choice',
            f'In this chapter, what does “{concept["term"]}” represent?', ans,
            f'{concept["term"]} ({concept["name"]}): {concept["meaning"]} Example: {concept["example"]}',
            choices=opts, topic=concept['term'], source=cid))
    for i in (0, 3):
        c = concepts[i]
        opts, ans = _choices_for(concepts, i, 'term')
        questions.append(_q(f'{cid}-name-{i+1}', 'single_choice',
            f'Which exact term is called “{c["name"]}” in this chapter?', ans,
            f'The reviewed term is {c["term"]}. {c["meaning"]}',
            choices=opts, topic=c['term'], source=cid))
    c = concepts[1]
    questions.append(_q(f'{cid}-true', 'true_false',
        f'True or false: “{c["term"]}” means: {c["meaning"]}', 'true',
        f'True. {c["name"]}: {c["meaning"]}', topic=c['term'], source=cid))
    c = concepts[2]
    wrong = concepts[3]
    questions.append(_q(f'{cid}-false', 'true_false',
        f'True or false: “{c["term"]}” means: {wrong["meaning"]}', 'false',
        f'False. {c["term"]} means: {c["meaning"]}', topic=c['term'], source=cid))
    for i in (2, 4):
        c = concepts[i]
        questions.append(_q(f'{cid}-fill-{i+1}', 'fill_blank',
            f'Write the exact symbol or term whose reviewed name is “{c["name"]}”.', c['term'],
            f'The term is “{c["term"]}”: {c["meaning"]}', topic=c['term'], source=cid))
    # Exactly two correct options. The selected pair may be in any order.
    selections = [concepts[0]['term'], concepts[1]['term'], concepts[2]['term'], concepts[3]['term']]
    questions.append(_q(f'{cid}-multiple', 'multiple_choice',
        f'Select BOTH terms: one called “{concepts[0]["name"]}” and one called “{concepts[1]["name"]}”.',
        ['opt-0', 'opt-1'], f'Both {selections[0]} and {selections[1]} are required. '
        f'{concepts[0]["meaning"]} {concepts[1]["meaning"]}', choices=selections,
        topic=f'{concepts[0]["term"]} + {concepts[1]["term"]}', source=cid))
    example = chapter['examples'][0]
    questions.append(_q(f'{cid}-output', 'predict_output',
        f'Based on the reviewed pseudocode example “{example["title"]}”, what is its exact expected result?\n\n{example["pseudocode"]}\n\nInputs: {example["input"]}',
        str(example['expected_output']),
        f'Expected result: {example["expected_output"]}. ' + ' '.join(example['walkthrough']),
        topic='Tracing and output', source=cid))
    c = concepts[5]
    opts, ans = _choices_for(concepts, 5, 'common_mistake')
    questions.append(_q(f'{cid}-bug', 'find_bug',
        f'Which common mistake should you avoid when using “{c["term"]}” in this chapter?', ans,
        f'{c["common_mistake"]} {c["meaning"]}', choices=opts,
        topic=c['term'], source=cid))
    if len(questions) != 15 or len({q['id'] for q in questions}) != 15:
        raise ValueError(f'Chapter bank must contain 15 unique questions: {cid}')
    return questions


def _preview_questions(lesson: dict, concept_map: dict) -> list[dict]:
    concepts = [concept_map[term] for term in lesson['concept_ids']]
    cid = lesson['id']
    questions = []
    for i, c in enumerate(concepts):
        opts = [x['meaning'] for x in concepts]
        # A fourth option is a clearly unrelated, explicit negative statement.
        opts.append('It always means that the entire program has finished running.')
        # Shift the correct option between positions.
        opts = opts[i:] + opts[:i]
        questions.append(_q(f'{cid}-term-{i+1}', 'single_choice',
            f'What does “{c["term"]}” represent in this introductory lesson?',
            f'opt-{opts.index(c["meaning"])}', f'{c["name"]}: {c["meaning"]} {c["example"]}',
            choices=opts, topic=c['term'], source=cid))
    c = concepts[1]
    questions.append(_q(f'{cid}-true', 'true_false',
        f'True or false: {c["term"]} is called “{c["name"]}”.', 'true',
        f'True. {c["term"]}: {c["meaning"]}', topic=c['term'], source=cid))
    questions.append(_q(f'{cid}-result', 'predict_output',
        f'What expected result does the reviewed lesson show for this example?\n\n{lesson["code"]}',
        str(lesson['expected_output']),
        f'The reviewed expected result is: {lesson["expected_output"]}. '
        + ' '.join(lesson['explanation']), topic='Expected result', source=cid))
    if len(questions) != 5:
        raise ValueError(f'Introductory quiz must contain five questions: {cid}')
    return questions


@lru_cache(maxsize=1)
def catalog() -> dict[str, dict]:
    bank: dict[str, dict] = {}
    for chapter in logic_foundation.curriculum()['chapters']:
        questions = _chapter_questions(chapter)
        cid = chapter['id']
        for kind, bank_id, selected in [
            ('lesson_quiz', f'{cid}-quiz', [*questions[:3], questions[8], questions[13]]),
            ('chapter_test', f'{cid}-test', questions),
        ]:
            bank[bank_id] = {'id': bank_id, 'course_id': 'logic', 'chapter_id': cid,
                'title': f'{chapter["title"]} — {"Lesson Knowledge Check" if kind == "lesson_quiz" else "Chapter Test"}',
                'kind': kind, 'version': VERSION, 'passing_percent': PASS_PERCENT,
                'questions': selected, 'status': 'available'}
    # 36 final questions, three spread across each of the twelve reviewed chapters.
    final = []
    for chapter in logic_foundation.curriculum()['chapters']:
        questions = _chapter_questions(chapter)
        final.extend([questions[2], questions[12], questions[13]])
    bank['logic-final'] = {'id': 'logic-final', 'course_id': 'logic', 'chapter_id': None,
        'title': 'Programming Logic — Final Examination', 'kind': 'course_final',
        'version': VERSION, 'passing_percent': PASS_PERCENT, 'status': 'available',
        'questions': final}
    previews = course_engine.catalog()
    for lesson in previews['lessons']:
        cid = lesson['course_id']
        aid = f'{cid}-intro-quiz'
        bank[aid] = {'id': aid, 'course_id': cid, 'chapter_id': lesson['chapter_id'],
            'title': f'{cid.upper()} — Introductory Lesson Quiz', 'kind': 'lesson_quiz',
            'version': VERSION, 'passing_percent': PASS_PERCENT, 'status': 'preview_only',
            'questions': _preview_questions(lesson, previews['concepts'][cid])}
    # New approved courses extend the catalog. Validate identifiers and each
    # published bank independently instead of freezing the global count.
    for course_bank in (python_assessments.assessments(), c_assessments.assessments(), cpp_assessments.assessments(), java_assessments.assessments(), r_assessments.assessments()):
        overlapping = set(bank).intersection(course_bank)
        if overlapping:
            raise ValueError(f'Duplicate assessment IDs across courses: {sorted(overlapping)}')
        bank.update(course_bank)
    for a in bank.values():
        ids = [q['id'] for q in a['questions']]
        if len(ids) != len(set(ids)):
            raise ValueError(f'Duplicate question ID in {a["id"]}')
    return bank


def available_assessments() -> list[dict]:
    return [metadata(a) for a in catalog().values()]


def metadata(assessment: dict) -> dict:
    return {k: v for k, v in assessment.items() if k != 'questions'} | {
        'question_count': len(assessment['questions']), 'max_points': len(assessment['questions'])}


def for_id(assessment_id: str) -> dict | None:
    return catalog().get(assessment_id)


def public_questions(assessment: dict) -> list[dict]:
    return [{k: v for k, v in q.items() if k not in ('answer', 'explanation')}
            for q in assessment['questions']]
