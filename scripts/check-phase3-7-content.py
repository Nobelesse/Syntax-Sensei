#!/usr/bin/env python3
"""Phase 3.7 Java course inventory and STRICT Java 17 example + capstone gate.

--compile is mandatory in the Windows release script. Inventory-only checks explicitly
report that executable code was not run. Runs only bundled, reviewed Java examples
in temporary directories; does not evaluate learners' submitted code.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
CONTENT=ROOT/'backend'/'curriculum'/'java_course.json'


def inventory():
    data=json.loads(CONTENT.read_text(encoding='utf-8'))
    chapters=data['chapters']
    assert data['course_id']=='java' and len(chapters)==18
    assert [c['id'] for c in chapters]==[f'java-{i:02d}' for i in range(1,19)]
    assert [c['sequence'] for c in chapters]==list(range(1,19))
    assert sum(len(c['sections']) for c in chapters)==90
    assert sum(len(c['examples']) for c in chapters)==54
    assert sum(len(c['exercises']) for c in chapters)==54
    assert sum(len(c['concepts']) for c in chapters)==144
    assert len(data['global_syntax'])>=50
    assert len(data['mini_projects'])==6
    assert sum(data['capstone']['rubric'].values())==100
    for c in chapters:
        assert len(c['sections'])==5 and all(len(s['body'])>=200 for s in c['sections'])
        assert len(c['examples'])==len(c['exercises'])==3
        assert len(c['concepts'])==8
        assert len({x['term'].casefold() for x in c['concepts']})==8
        for e in c['examples']:
            assert e['expected_output'] and 'class Main' in e['code']
            assert len(e['line_explanations'])>=3
            assert all(len(row['explanation'])>15 for row in e['line_explanations'])
            assert len(e['walkthrough'])>=2
        assert all(x['hint'] and x['reference_solution'] and x['review'] for x in c['exercises'])
    from backend.app import assessment_bank,java_assessments
    bank=java_assessments.assessments()
    for i in range(1,19):
        cid=f'java-{i:02d}'
        assert len(bank[cid+'-quiz']['questions'])==5
        assert len(bank[cid+'-test']['questions'])==15
    assert len(bank['java-final']['questions'])==36
    catalog=assessment_bank.catalog()
    assert len(catalog)==len(set(catalog)) and len(catalog)>=183
    assert set(bank).issubset(catalog)
    assert all(catalog[k] == v for k,v in bank.items())
    print('PASS: 18 Java chapters, 90 theory sections, 54 examples, 54 exercises, 144 chapter concepts + '
          f'{len(data["global_syntax"])} global definitions; 37 Java assessments; at least 183 platform assessments.')
    return data


def run_reviewed_java(data):
    javac=shutil.which('javac')
    java=shutil.which('java')
    if not javac or not java:
        raise RuntimeError('Missing Java Development Kit. Install JDK 17 or newer and add javac and java to PATH. Java verification NOT RUN.')
    proc=subprocess.run([javac,'-version'],capture_output=True,text=True,timeout=10)
    if proc.returncode:
        raise RuntimeError('javac --version failed: '+proc.stderr)
    print('Detected compiler:',proc.stdout.strip() or proc.stderr.strip())
    examples=[e for ch in data['chapters'] for e in ch['examples']]
    with tempfile.TemporaryDirectory(prefix='ss-java-17-') as temp_dir:
        temp=Path(temp_dir)
        def execute(ex):
            target=temp/ex['id'];target.mkdir(parents=True,exist_ok=False)
            source=target/'Main.java';source.write_text(ex['code']+'\n',encoding='utf-8')
            build=subprocess.run([javac,'--release','17','-encoding','UTF-8',str(source)],cwd=target,
                                 capture_output=True,text=True,encoding='utf-8',timeout=60)
            if build.returncode:
                raise AssertionError(f'javac --release 17 FAILED: {ex["id"]}\n{build.stderr}')
            result=subprocess.run([java,'-cp',str(target),'Main'],cwd=target,capture_output=True,
                                  text=True,encoding='utf-8',timeout=20)
            actual=result.stdout.replace('\r\n','\n')
            expected=ex['expected_output'].replace('\r\n','\n')
            if result.returncode or actual!=expected or result.stderr.strip():
                raise AssertionError(f'Java output/runtime FAILED: {ex["id"]}\nactual={actual!r}\nexpected={expected!r}\nerror={result.stderr}')
            return ex['id']
        with ThreadPoolExecutor(max_workers=3) as pool:
            results=list(pool.map(execute,examples))
        assert len(results)==54 and len(set(results))==54
        classes=temp/'capstone_classes';classes.mkdir()
        cap=ROOT/'examples'/'java_capstone'
        java_files=sorted(cap.glob('*.java'))
        assert len(java_files)==4
        build=subprocess.run([javac,'--release','17','-encoding','UTF-8','-d',str(classes),*[str(f) for f in java_files]],
                             capture_output=True,text=True,encoding='utf-8',timeout=75)
        if build.returncode:raise AssertionError(f'Java capstone compilation FAILED: {build.stderr}')
        result=subprocess.run([java,'-cp',str(classes),'StudentRepositoryTest'],cwd=temp,
                              capture_output=True,text=True,encoding='utf-8',timeout=25)
        if result.returncode or 'PASS: Java capstone 20 checks' not in result.stdout:
            raise AssertionError(f'Java capstone reference tests FAILED: {result.stdout}\n{result.stderr}')
        cli=subprocess.run([java,'-cp',str(classes),'StudentCli',str(temp/'unused-records.txt')],
                           input='5\n',cwd=temp,capture_output=True,text=True,encoding='utf-8',timeout=20)
        if cli.returncode or '1 Add' not in cli.stdout or (temp/'unused-records.txt').exists():
            raise AssertionError(f'Java CLI smoke check FAILED: {cli.stdout} {cli.stderr}')
    print('PASS: 54/54 Java examples compiled with javac --release 17, outputs verified; Java capstone 20 tests + CLI passed.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--compile',action='store_true',help='STRICT required JDK compilation and execution')
    args=parser.parse_args()
    content=inventory()
    if args.compile:run_reviewed_java(content)
    else:print('NOT VERIFIED: Java examples and capstone were NOT compiled by inventory-only check; run --compile.')
