#!/usr/bin/env python3
"""Phase 3.6 deterministic C++20 inventory and optional strict C++ compiler gate.

--compile REQUIREs compiler; never silently treats C++ compilation as passed.
No learner code, DB or network accessed. Only verified bundled teaching examples.
"""
import argparse, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CONTENT=ROOT/'backend'/'curriculum'/'cpp_course.json'

def inventory():
    data=json.loads(CONTENT.read_text(encoding='utf8'));chapters=data['chapters']
    assert data['course_id']=='cpp' and len(chapters)==18
    assert [c['id'] for c in chapters]==[f'cpp-{i:02d}' for i in range(1,19)]
    assert [c['sequence'] for c in chapters]==list(range(1,19))
    assert sum(len(c['sections']) for c in chapters)==90
    assert sum(len(c['examples']) for c in chapters)==54
    assert sum(len(c['exercises']) for c in chapters)==54
    assert sum(len(c['concepts']) for c in chapters)==144
    assert len(data['global_syntax'])==99
    assert len(data['mini_projects'])==6
    assert sum(data['capstone']['rubric'].values())==100
    for c in chapters:
        assert len(c['sections'])==5 and all(len(s['body'])>200 for s in c['sections'])
        assert len(c['examples'])==len(c['exercises'])==3
        assert len(c['concepts'])==8
        for e in c['examples']:
            assert e['expected_output'] is not None
            assert len(e['line_explanations'])>=3
            assert all(row.get('code') is not None and len(row.get('explanation',''))>10 for row in e['line_explanations'])
        for ex in c['exercises']:
            assert ex['reference_solution'] and ex['hint'] and ex['review']
    from backend.app import assessment_bank
    for n in range(1,19):
        cid=f'cpp-{n:02d}'
        assert len(assessment_bank.for_id(cid+'-quiz')['questions'])==5
        assert len(assessment_bank.for_id(cid+'-test')['questions'])==15
    assert len(assessment_bank.for_id('cpp-final')['questions'])==36
    assert len(assessment_bank.catalog())==146
    assert len(set(assessment_bank.catalog()))==146
    print('PASS: 18 C++ chapters; 90 theory sections; 54 examples; 54 exercises; 243 glossary entries; 37 assessments.')
    return data

def compile_and_run(data,compiler):
    path=shutil.which(compiler)
    if not path:raise RuntimeError(f'{compiler} not available; strict C++20 verification NOT run')
    with tempfile.TemporaryDirectory(prefix='ss-cpp20-') as directory:
        tmp=Path(directory)
        all_examples=[ex for ch in data['chapters'] for ex in ch['examples']]
        def compile_example(ex):
            # Every worker has a distinct source/output path, avoiding races.
            base=tmp/ex['id'];base.mkdir()
            src=base/'example.cpp';exe=base/('example.exe' if sys.platform=='win32' else 'example')
            src.write_text(ex['code']+'\n',encoding='utf8')
            b=subprocess.run([path,'-std=c++20','-Wall','-Wextra','-Wpedantic','-Werror',str(src),'-o',str(exe)],capture_output=True,text=True,timeout=60)
            if b.returncode:raise AssertionError(f'{compiler} C++20 build FAILED: {ex["id"]}\n{b.stderr}')
            r=subprocess.run([str(exe)],cwd=str(base),capture_output=True,text=True,timeout=15)
            actual=r.stdout.replace('\r\n','\n')
            if r.returncode or actual!=ex['expected_output']:
                raise AssertionError(f'{compiler} C++20 output mismatch: {ex["id"]}; actual={actual!r} expected={ex["expected_output"]!r} error={r.stderr}')
            return ex['id']
        with ThreadPoolExecutor(max_workers=4) as executor:
            results=list(executor.map(compile_example,all_examples))
        count=len(results)
        assert count==54
        cap=ROOT/'examples'/'cpp_capstone';exe=tmp/('cpp_test.exe' if sys.platform=='win32' else 'cpp_test')
        b=subprocess.run([path,'-std=c++20','-Wall','-Wextra','-Wpedantic','-Werror',str(cap/'student_records.cpp'),str(cap/'test_student_records.cpp'),'-o',str(exe)],capture_output=True,text=True,timeout=90)
        if b.returncode:raise AssertionError(f'C++ capstone build failed: {b.stderr}')
        r=subprocess.run([str(exe)],cwd=directory,capture_output=True,text=True,timeout=30)
        if r.returncode or not r.stdout.startswith('PASS: C++ capstone'):
            raise AssertionError(f'C++ capstone test failed: {r.stdout}\n{r.stderr}')
        cli=tmp/('cpp_cli.exe' if sys.platform=='win32' else 'cpp_cli')
        b=subprocess.run([path,'-std=c++20','-Wall','-Wextra','-Wpedantic','-Werror',str(cap/'student_records.cpp'),str(cap/'cli.cpp'),'-o',str(cli)],capture_output=True,text=True,timeout=90)
        if b.returncode:raise AssertionError(f'C++ CLI build failed: {b.stderr}')
        print(f'PASS: {count} C++20 examples, capstone tests and CLI compiled with {compiler}.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compile',action='store_true')
    p.add_argument('--compiler',default='g++')
    a=p.parse_args();sys.path.insert(0,str(ROOT));data=inventory()
    if a.compile:compile_and_run(data,a.compiler)
    else:print('NOT VERIFIED: C++ samples and capstone were not compiled during this inventory-only command.')
if __name__=='__main__':main()
