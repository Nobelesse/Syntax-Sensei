# Phase 3.4 — Python Course Acceptance Plan

This is a **manual acceptance requirement**, not an assertion that all tests have passed on the user's machine.

## Installation, automated checks and safety

1. Extract ZIP; run installer `-ValidateOnly` without changes.
2. Install against exactly accepted Phase3.3/Test Fix 01 source; verify source backup folder and source hashes.
3. Existing 63 Python tests + 8 new Python tests pass (71 total), and prior Phase3.1/3.2/3.3 inventory checks still pass.
4. The 54 **reviewed** Python examples execute with documented outputs under the content validator.
5. All expected 28 React/Vitest tests pass, TS checks and Vite production build pass.
6. Run `npm audit` (zero vulnerabilities expected) and `npx --no-install vsce ls` (new backend Python and JSON packaged).
7. Run capstone reference tests: `python -m unittest discover -s examples/python_capstone -v`.

## Curriculum, teaching and practice

1. Python course opens via Course Academy; no duplicate Learn Python sidebar entry.
2. All 18 chapter titles and deep theory sections display, including from beginner through advanced core.
3. Each chapter has 3 code samples, expected output, line-by-line annotations, 3 graded exercises, and 6 chapter-specific concepts.
4. Select punctuation/keywords (`=`, `**`, `()`, `:`, `return`) and verify contextual/global definitions; unknown selections clearly show no reviewed definition.
5. Verify six mini-project briefs and copy code button; learner code never auto-executes.
6. Access original 3 saved Python preview lessons; old progress remains unchanged.
7. Validate beginner accessibility: keyboard focus, Enter/Space, narrow windows, dark/light/system theme and reduced motion.

## Exams, progress and capstone

1. Assessment Center shows 37 **new** Python assessments as well as all earlier Logic and introductory assessments (74 overall).
2. Test lesson quiz (5), chapter test (15), final (36) and 70%-threshold scoring.
3. Confirm no grading answer leaks before submission; detailed feedback after submission.
4. Verify saved attempt history, retakes and weak topics across Extension Development Host restarts.
5. Studied status is saved separately; master a chapter only after studying AND passing its chapter test.
6. Final exam pass **does not** award course completion or auto-grade capstone.
7. Inspect capstone starter, specification, rubric and reference project; run its unit tests.
8. Regression: Ollama Live/Fast Reliable, copy actions, question navigator, old progress, SQLite DB and themes remain functional.

## GitHub workflow

Review `git status`; stage only the specific files listed in the delivery instructions; verify `git diff --cached --check` and `git --no-pager diff --cached` for secrets/unintended data. Commit and push only after all reviews. Confirm the final commit on `https://github.com/Nobelesse/Syntax-Sensei`, then send complete acceptance report. **Phase 3.5 is NOT authorized** by installation or acceptance of Phase 3.4.
