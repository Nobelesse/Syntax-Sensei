"""Offline content inventory and reviewed-example verification (no learner code)."""
from pathlib import Path
import ast
import json
import subprocess
import tempfile
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.app import python_curriculum, assessment_bank, python_assessments


def main():
    content=python_curriculum.curriculum()
    chapters=content['chapters']
    assert len(chapters)==18
    assert len(content['mini_projects'])==6
    assert len({c['id'] for c in chapters})==18
    assert sum(len(c['sections']) for c in chapters)==72
    assert sum(len(c['examples']) for c in chapters)==54
    assert sum(len(c['exercises']) for c in chapters)==54
    assert sum(len(c['concepts']) for c in chapters)==108
    assert len(python_curriculum.GLOBAL_SYNTAX)>=40
    runnable=[]
    for chapter in chapters:
        assert len({x['term'].casefold() for x in chapter['concepts']}) == len(chapter['concepts'])
        for section in chapter['sections']:
            assert len(section['body']) >= 200
        for exercise in chapter['exercises']:
            ast.parse(exercise['reference_solution'])
        for example in chapter['examples']:
            ast.parse(example['code'])
            assert len(example['line_explanations'])==len([line for line in example['code'].splitlines() if line.strip()])
            runnable.append(example)
    def check_example(example):
        with tempfile.TemporaryDirectory() as folder:
            result=subprocess.run([sys.executable,'-I','-c',example['code']],
                                  cwd=folder,capture_output=True,text=True,timeout=12,check=True,encoding='utf-8')
        if result.stdout.strip() != example['expected_output'].strip():
            raise AssertionError(f"Wrong expected output for {example['id']}: {result.stdout!r} != {example['expected_output']!r}")
        if result.stderr.strip():
            raise AssertionError(f"Unexpected stderr for {example['id']}: {result.stderr}")
        return example['id']
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check_example,runnable))
    python_banks=python_assessments.assessments()
    assert len(python_banks)==37
    # Validate Python's published bank within the shared catalog. The catalog grows
    # as other approved language tracks are released; it must not stay fixed at 74.
    shared_catalog = assessment_bank.catalog()
    assert len(shared_catalog) >= len(python_banks)
    assert all(shared_catalog.get(aid) == assessment for aid, assessment in python_banks.items()), (
        'Published Python assessments are missing or changed in the shared catalog'
    )
    assert sum(len(a['questions']) for a in python_banks.values())==18*5+18*15+36
    assert set(q['type'] for a in python_banks.values() for q in a['questions'])=={
        'single_choice','multiple_choice','true_false','fill_blank','predict_output','find_bug'}
    print('PASS: 18 Python chapters, 72 theory sections, 54 executed examples, 54 exercises, 108 chapter glossary entries + 49 universal concepts; 37 Python assessments (396 questions).')

if __name__=='__main__':main()
