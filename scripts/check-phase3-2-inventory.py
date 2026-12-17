"""Milestone 3.2 standalone inventory and deterministic example validation.

Invoked directly from PowerShell to avoid nested Python -c quoting errors.
"""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

from backend.app import logic_foundation, logic_examples  # noqa: E402


def validate():
    data=logic_foundation.curriculum()
    chapters=data['chapters']
    totals=(len(chapters),sum(len(c['sections']) for c in chapters),
            sum(len(c['examples']) for c in chapters),
            sum(len(c['exercises']) for c in chapters),
            sum(len(c['concepts']) for c in chapters))
    expected=(12,48,24,36,72)
    if totals != expected:
        raise ValueError(f'Unexpected logic inventory {totals}; expected {expected}')
    for ch in chapters:
        for ex in ch['examples']:
            v=ex['verification']
            impl=getattr(logic_examples,v['function'])
            result=impl(*v['arguments'])
            if isinstance(result,float) and result.is_integer():
                result=int(result)
            if str(result) != ex['expected_output'] or str(result) != str(v['expected']):
                raise ValueError(f"Worked example {ex['id']} fails deterministic verification")
    return totals


if __name__=='__main__':
    try:
        n,s,e,p,g=validate()
        print(f'PASS: {n} chapters, {s} detailed concept sections, {e} verified examples, {p} exercises, {g} reviewed glossary entries.')
    except Exception as error:
        print(f'FAIL: Phase 3.2 inventory: {error}',file=sys.stderr)
        raise SystemExit(1)
