# Syntax-Sensei Phase 3.4 — Complete Python Course

## What is added

A reviewed, locally packaged, **18-chapter Python curriculum** covering beginner foundations, core language features, OOP, data models, testing, standard library, concurrency, and capstone engineering. Every chapter ships with three learning objectives, four topic-specific theory sections, three source examples and expected outputs, source-line explanations, six chapter-specific concepts, three progressively harder exercises with optional hints/reference solutions, a 5-question lesson quiz and a 15-question chapter assessment. There are six integrated mini-projects; the 36-question final covers all 18 chapters.

Beyond the chapter-specific concept library, a Python-wide reviewed glossary defines 49 common operators, symbols and keywords (the lesson context-specific definition takes priority). Highlight a word/symbol and use Explain selection; unfamiliar selections are honestly reported as not reviewed rather than being generated without evidence.

All examples were checked with isolated CPython runs during package validation. Examples are **not executed automatically in the learner's workspace**. Learners may copy the examples into their own VS Code files and run them intentionally using their own Python installation.

## How to navigate

Open VS Code → `F5` → `Syntax-Sensei: Open Learning Dashboard` → `Course Academy` → `Python`.

The existing three original Python preview lessons remain reachable through **Continue saved fundamentals**, and prior progress is deliberately retained separately. Chapter navigation, exercises, worked examples and explanations are visible in the full Python course. Choose **Lesson quiz**, **Chapter test** or **Final exam** to navigate to the offline Assessment Center. Return to Python to continue your selected chapter.

## Learning outcomes and scope

- 18 reviewed chapter units with four detailed conceptual sections each (72 theory sections).
- 54 actual executed sample programs with reviewed expected output and line-based explanations.
- 54 practice exercises, graded Beginner/Intermediate/Advanced, with hints and reference solutions.
- Six integration projects: Receipt Calculator, Gradebook Collections, Modular Quiz, Object-Oriented Library, Test-Driven File Analyzer, Concurrent Report Pipeline.
- 108 chapter-specific symbols/terms plus 49 universal Python syntax definitions.
- 37 new Python assessments (18×5-question lesson quizzes, 18×15-question chapter tests, and one 36-question final) with 396 question slots, 70% passing, history and retakes.
- A substantial **Offline Student Records & Analytics Manager** capstone specification with six local reference-implementation tests at `examples/python_capstone`. It demonstrates SQLite persistence, data validation, unit testing, CSV export, and a CLI.

This is the first full *core-track release*, not a claim to document every third-party Python library. The future scope extensions are separate approved milestones.

## Data safety

- No old route, published Logic assessment, or Phase 1/2 data table is removed.
- Uses the established `course_progress` and `assessment_attempts` SQLite tables; **no database schema migration** is introduced by this milestone.
- New studied progress uses `course_id='python'` and IDs `python-01` through `python-18`, which do not overlap original legacy preview lesson identifiers.
- Existing assessment attempts retain immutable question-and-answer snapshots.
- No code is executed automatically from an exercise, editor selection, or user submission. Code snippets are author-reviewed data.
- Source installer refuses to modify files that differ from the accepted 3.3 + Test Fix 01 baseline, and creates a verified backup.

## Capstone completion and honest limits

Studied ≠ mastered. Mastery requires a studied marker AND a passing chapter test. A final exam pass does not complete the course. The capstone is currently **rubric-guided/manual review**: students develop the solution and verify tests themselves, but the app does not auto-grade an arbitrary project, award an external credential, or promise a sandboxed code executor. VS Code and Python are needed to run and test projects outside the read-only lesson viewer.

## Local validation

```powershell
Set-Location 'E:\Projects\Syntax-Sensei'
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-4.ps1
npm run build
npm audit
npx --no-install vsce ls
```

Targets: **71 Python tests**, **28 React/Vitest tests**, inventory validators, checked example outputs, successful TS/Vite compilation and VSCE packaging, zero npm vulnerabilities. Report failures with full terminal logs and screenshots; don't mark any unchecked item as passed.

## Reference documentation

- `docs/PHASE3_4_ACCEPTANCE.md` — detailed QA checklist and manual tests.
- `examples/python_capstone/README.md` — capstone reference instructions. This reference code is educational and deliberately independent of the Python-course runtime.
- `scripts/check-phase3-4-content.py` — content coverage + deterministic author-example verification.
