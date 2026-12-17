"""Reviewed Python questions, deterministically composed from published lessons.

The questions are derived from explicit reviewed concept descriptions and verified
code/output examples; never from an AI model at grading time.
"""
from . import python_curriculum

PASS_PERCENT = 70
VERSION = 1


def question(qid: str, kind: str, prompt: str, answer, explanation: str,
             *, topic: str, source: str, choices=None) -> dict:
    result = {'id': qid, 'type': kind, 'prompt': prompt, 'answer': answer,
              'explanation': explanation, 'topic': topic, 'source': source, 'points': 1}
    if choices is not None:
        result['choices'] = [{'id': f'opt-{index}', 'text': text}
                             for index, text in enumerate(choices)]
    return result


def _options(values: list[str], correct_index: int) -> tuple[list[str], str]:
    if len(set(values)) < 4:
        raise ValueError('Question requires four distinct answers')
    choices = [values[correct_index]]
    for offset in range(1, len(values)):
        alternate = values[(correct_index + offset) % len(values)]
        if alternate not in choices:
            choices.append(alternate)
        if len(choices) == 4:
            break
    shift = correct_index % 4
    choices = choices[shift:] + choices[:shift]
    return choices, f'opt-{choices.index(values[correct_index])}'


def chapter_questions(chapter: dict) -> list[dict]:
    cid = chapter['id']
    concepts = chapter['concepts']
    questions: list[dict] = []
    for i in range(5):
        c = concepts[i]
        choices, correct = _options([x['meaning'] for x in concepts], i)
        questions.append(question(f'{cid}-meaning-{i+1}', 'single_choice',
            f'In {chapter["title"]}, which description correctly defines “{c["term"]}”?', correct,
            f'{c["term"]} is called {c["name"]}. {c["meaning"]} Why it matters: {c["why"]} '
            f'Watch out: {c["common_mistake"]}', topic=c['term'], source=cid, choices=choices))
    terms = [c['term'] for c in concepts[:4]]
    questions.append(question(f'{cid}-multi', 'multiple_choice',
        f'Select both terms: one called “{concepts[0]["name"]}” and one called “{concepts[1]["name"]}”.',
        ['opt-0', 'opt-1'], f'The two correct terms are {terms[0]} and {terms[1]}. '
        f'{concepts[0]["meaning"]} {concepts[1]["meaning"]}',
        topic=f'{terms[0]} + {terms[1]}',source=cid,choices=terms))
    for i in (2, 5):
        c=concepts[i]
        questions.append(question(f'{cid}-fill-{i}', 'fill_blank',
            f'Write the exact term or symbol defined as “{c["name"]}”.',c['term'],
            f'{c["term"]}: {c["meaning"]} {c["why"]}',topic=c['term'],source=cid))
    questions.append(question(f'{cid}-true','true_false',
        f'True or false: “{concepts[0]["term"]}” means: {concepts[0]["meaning"]}', 'true',
        f'True. {concepts[0]["why"]}',topic=concepts[0]['term'],source=cid))
    questions.append(question(f'{cid}-false','true_false',
        f'True or false: “{concepts[1]["term"]}” means: {concepts[2]["meaning"]}', 'false',
        f'False. {concepts[1]["term"]} means {concepts[1]["meaning"]}',
        topic=concepts[1]['term'],source=cid))
    for index, example in enumerate(chapter['examples']):
        questions.append(question(f'{cid}-output-{index+1}', 'predict_output',
            f'Predict the exact standard output of the reviewed example “{example["title"]}”.\n\n{example["code"]}',
            example['expected_output'],
            f'Expected output:\n{example["expected_output"]}\n\n' + ' '.join(example['walkthrough']),
            topic=f'Execution trace: {example["title"]}',source=cid))
    for i in (4, 5):
        c=concepts[i]
        choices, correct = _options([x['common_mistake'] for x in concepts], i)
        questions.append(question(f'{cid}-bug-{i}','find_bug',
            f'Which mistake is relevant when using “{c["term"]}” in this chapter?', correct,
            f'The mistake to avoid is: {c["common_mistake"]} Correct concept: {c["meaning"]}',
            topic=c['term'],source=cid,choices=choices))
    if len(questions)!=15 or len({q['id'] for q in questions})!=15:
        raise ValueError(f'Invalid chapter question bank: {cid}')
    return questions


def assessments() -> dict[str, dict]:
    bank = {}
    chapters = python_curriculum.curriculum()['chapters']
    for ch in chapters:
        cid=ch['id'];questions=chapter_questions(ch)
        for kind, aid, selected in [
            ('lesson_quiz',f'{cid}-quiz',[questions[0],questions[1],questions[5],questions[8],questions[10]]),
            ('chapter_test',f'{cid}-test',questions)]:
            bank[aid]={'id':aid,'course_id':'python','chapter_id':cid,'title':f'{ch["title"]} — {"Lesson Quiz" if kind=="lesson_quiz" else "Chapter Test"}',
                       'kind':kind,'version':VERSION,'passing_percent':PASS_PERCENT,
                       'status':'reviewed_available','questions':selected}
    final_questions=[]
    for index,ch in enumerate(chapters):
        questions=chapter_questions(ch)
        final_questions.extend([questions[index%5], questions[10+(index%3)]])
    assert len(final_questions)==36 and len({q['id'] for q in final_questions})==36
    bank['python-final']={'id':'python-final','course_id':'python','chapter_id':None,
        'title':'Complete Python — Final Examination','kind':'course_final',
        'version':VERSION,'passing_percent':PASS_PERCENT,'status':'reviewed_available',
        'questions':final_questions}
    assert len(bank)==37
    return bank
