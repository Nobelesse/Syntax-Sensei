#!/usr/bin/env python3
"""Phase 3.8 Base R inventory and STRICT Rscript --vanilla execution gate.

Only bundled offline examples are run, in disposable directories. Learner input is
never executed here or by the extension. An R runtime is REQUIRED with --execute;
missing R or mismatched output is a hard failure, not a skipped or passed test.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'backend' / 'curriculum' / 'r_course.json'
sys.path.insert(0, str(ROOT))


def inventory():
    from backend.app import assessment_bank, r_assessments
    data = json.loads(CONTENT.read_text(encoding='utf-8'))
    chapters = data['chapters']
    assert data['course_id'] == 'r'
    assert len(chapters) == 17
    assert [c['id'] for c in chapters] == [f'r-{i:02d}' for i in range(1, 18)]
    assert [c['sequence'] for c in chapters] == list(range(1, 18))
    assert sum(len(c['sections']) for c in chapters) == 85
    assert sum(len(c['examples']) for c in chapters) == 51
    assert sum(len(c['exercises']) for c in chapters) == 51
    assert sum(len(c['concepts']) for c in chapters) == 102
    assert len(data['mini_projects']) == 6
    assert len(data['global_syntax']) >= 60
    assert sum(data['capstone']['rubric'].values()) == 100
    assert 'review' in data['capstone']['evaluation'].casefold()
    for c in chapters:
        assert len(c['sections']) == 5
        assert all(len(s['body']) >= 300 for s in c['sections'])
        assert len(c['concepts']) == 6 and len({x['term'].casefold() for x in c['concepts']}) == 6
        assert len(c['examples']) == len(c['exercises']) == 3
        for ex in c['examples']:
            code_lines = [line for line in ex['code'].splitlines() if line.strip()]
            assert ex['expected_output'] and ex['code'] and ex['line_explanations']
            assert len(ex['line_explanations']) == len(code_lines)
            assert all(len(row['explanation']) > 25 for row in ex['line_explanations'])
            assert len(ex['walkthrough']) >= 2
        assert all(x['hint'] and x['reference_solution'] and x['review'] for x in c['exercises'])
    bank = r_assessments.assessments()
    assert len(bank) == 35
    for i in range(1, 18):
        cid = f'r-{i:02d}'
        assert len(bank[cid+'-quiz']['questions']) == 5
        assert len(bank[cid+'-test']['questions']) == 15
    assert len(bank['r-final']['questions']) == 34
    catalog = assessment_bank.catalog()
    assert set(bank).issubset(catalog)
    assert all(catalog[k] == value for k, value in bank.items())
    assert len(catalog) == len(set(catalog)) == 218
    print('PASS: 17 R chapters; 85 theory sections; 51 examples; 51 exercises; '
          f'102 local + {len(data["global_syntax"])} global glossary entries; 35 R assessments; 218 platform assessments.')
    return data


def execute(data):
    compiler = shutil.which('Rscript')
    if compiler is None:
        raise RuntimeError('Rscript not found. R 4.2+ must be installed and on PATH. R output verification NOT performed.')
    version = subprocess.run([compiler, '--version'], capture_output=True, text=True, timeout=10)
    version_text = (version.stdout or version.stderr).strip()
    import re
    m = re.search(r'version (\d+)\.(\d+)', version_text, flags=re.IGNORECASE)
    if version.returncode != 0 or m is None or (int(m.group(1)), int(m.group(2))) < (4, 2):
        raise RuntimeError(f'R 4.2+ required; detected {version_text!r}')
    print('Detected R runtime:', version_text)
    env = os.environ.copy()
    env.update({'R_DEFAULT_PACKAGES': 'datasets,utils,grDevices,graphics,stats,methods',
                'R_LIBS_USER': '', 'R_LIBS_SITE': ''})
    with tempfile.TemporaryDirectory(prefix='ss-base-r-') as folder:
        workspace = Path(folder)
        completed = []
        for chapter in data['chapters']:
            for ex in chapter['examples']:
                case = workspace / ex['id']
                case.mkdir()
                script = case / 'example.R'
                script.write_text(ex['code'], encoding='utf-8')
                result = subprocess.run([compiler, '--vanilla', str(script)], cwd=case, env=env,
                                        capture_output=True, text=True, encoding='utf-8', timeout=20)
                actual = result.stdout.replace('\r\n', '\n')
                expected = ex['expected_output'].replace('\r\n', '\n')
                if result.returncode != 0 or actual != expected or result.stderr.strip():
                    raise AssertionError(f'Rscript execution mismatch in {ex["id"]}: '
                                         f'return={result.returncode}, actual={actual!r}, expected={expected!r}, '
                                         f'stderr={result.stderr!r}')
                completed.append(ex['id'])
        assert len(completed) == 51 and len(set(completed)) == 51
        reference = ROOT / 'examples' / 'r_capstone'
        result = subprocess.run([compiler, '--vanilla', str(reference / 'test_student_records.R')],
                                cwd=reference, env=env, capture_output=True, text=True,
                                encoding='utf-8', timeout=30)
        if result.returncode != 0 or 'PASS: R capstone CRUD, validation, report, RDS and CSV tests' not in result.stdout or result.stderr.strip():
            raise AssertionError(f'Base R capstone failed: stdout={result.stdout!r}, stderr={result.stderr!r}')
    print('PASS: 51 Rscript --vanilla examples matched expected output; R capstone test suite passed.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--execute', action='store_true', help='Require real R 4.2+ and execute all examples/capstone')
    args = p.parse_args()
    data = inventory()
    if args.execute:
        execute(data)
    else:
        print('NOT VERIFIED: R programs and capstone were not run. Use --execute with Rscript 4.2+ on Windows.')

if __name__ == '__main__':
    main()
