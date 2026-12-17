#!/usr/bin/env python3
"""Deterministic C-course inventory and optional GCC/Clang execution gate.

Run with --compile to compile/run every published C example with strict C17 flags.
This is a release/content test only. It never runs learner-submitted code.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / 'backend' / 'curriculum' / 'c_course.json'


def inventory():
    data = json.loads(COURSE.read_text(encoding='utf-8'))
    chapters = data['chapters']
    assert len(chapters) == 17, 'C course requires 17 distinct chapters'
    assert [c['id'] for c in chapters] == [f'c-{i:02d}' for i in range(1,18)]
    assert sum(len(c['sections']) for c in chapters) == 85
    assert sum(len(c['examples']) for c in chapters) == 51
    assert sum(len(c['exercises']) for c in chapters) == 51
    assert sum(len(c['concepts']) for c in chapters) == 102
    assert len(data['global_syntax']) == 111
    assert len(data['mini_projects']) == 5
    for chapter in chapters:
        assert len(chapter['sections']) == 5
        assert all(len(s['body']) > 180 for s in chapter['sections']), f'Insufficient lesson theory in {chapter["id"]}'
        assert len(chapter['examples']) == 3 and len(chapter['exercises']) == 3
        for ex in chapter['examples']:
            assert len(ex['line_explanations']) >= 2 and all(r['explanation'].strip() for r in ex['line_explanations'])
            assert ex['expected_output'] is not None
    from backend.app import assessment_bank
    for n in range(1,18):
        cid=f'c-{n:02d}'
        assert len(assessment_bank.for_id(cid+'-quiz')['questions'])==5
        assert len(assessment_bank.for_id(cid+'-test')['questions'])==15
    assert len(assessment_bank.for_id('c-final')['questions'])==34
    print('PASS: 17 C chapters; 85 theory sections; 51 examples; 51 exercises; 213 glossary entries; 35 C assessments.')
    return data


def compile_and_run(data, compiler):
    path = shutil.which(compiler)
    if not path:
        raise RuntimeError(f'{compiler} compiler not found: release content execution NOT VERIFIED')
    with tempfile.TemporaryDirectory(prefix='ss-c17-verify-') as tmp:
        work=Path(tmp)
        count=0
        for chapter in data['chapters']:
            for example in chapter['examples']:
                source=work / 'example.c'
                exe=work / ('example.exe' if sys.platform == 'win32' else 'example')
                source.write_text(example['code']+'\n',encoding='utf-8')
                build=subprocess.run([path,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',str(source),'-o',str(exe)],capture_output=True,text=True,timeout=30)
                if build.returncode:
                    raise AssertionError(f'{compiler} compilation FAILED: {example["id"]}\n{build.stderr}')
                execute=subprocess.run([str(exe)],capture_output=True,text=True,timeout=10)
                if execute.returncode or execute.stdout.replace('\r\n','\n')!=example['expected_output']:
                    raise AssertionError(f'{compiler} output mismatch in {example["id"]}: {execute.stdout!r} expected {example["expected_output"]!r}; stderr={execute.stderr!r}')
                count+=1
        assert count==51
        cap=ROOT / 'examples' / 'c_capstone'
        exe=work / ('test_capstone.exe' if sys.platform == 'win32' else 'test_capstone')
        build=subprocess.run([path,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror','-DSTUDENT_RECORDS_TEST',str(cap/'student_records.c'),str(cap/'test_student_records.c'),'-o',str(exe)],capture_output=True,text=True,timeout=45)
        if build.returncode: raise AssertionError('Capstone compilation failed: '+build.stderr)
        execute=subprocess.run([str(exe)],cwd=str(work),capture_output=True,text=True,timeout=20)
        if execute.returncode: raise AssertionError('Capstone tests failed: '+execute.stdout+execute.stderr)
        print(f'PASS: {count} C17 examples and capstone tests compiled/executed with {compiler}.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compile',action='store_true',help='Require compiler verification of all content and capstone')
    parser.add_argument('--compiler',default='gcc',help='Compiler to use (gcc or clang recommended)')
    args=parser.parse_args()
    sys.path.insert(0,str(ROOT))
    data=inventory()
    if args.compile:compile_and_run(data,args.compiler)
    else:print('NOT VERIFIED: C executable examples were not rerun (use --compile).')

if __name__=='__main__':main()
