# Phase 3.5 — Human acceptance checklist

An unchecked item is **NOT PASSED / NOT CONFIRMED**. Report failures before staging or pushing Git changes.

## A — Preflight & automation

- A1: ZIP extracted; preflight script completed successfully on a disposable copy.
- A2: Guarded ValidateOnly passed and installer produced source backup.
- A3: Full Python regression suite passed, including C API and persistence checks.
- A4: Full React/Vitest suite and TypeScript extension/webview compilation passed.
- A5: Vite build passed; npm audit reports zero vulnerabilities.
- A6: VSCE packaging inventory contains C curriculum and backend integration.
- A7: 51 C17 examples compiled and matched output with GCC/Clang; C capstone tests passed (report any Windows compiler unavailability).
- A8: Existing lesson, assessment and database progress survived installation.

## B — C learning content

- B1: C course opens through Course Academy; all 17 chapters and objectives available.
- B2: Theory explains C symbols and concepts in depth, at beginner level and accurate for C17.
- B3: Verified runnable code, expected output and line-by-line explanations are understandable.
- B4: Pointer/memory/signed overflow/undefined behavior explanations are technically accurate.
- B5: Explain This gives reviewed context for operators, expressions and C vocabulary; unknown terms honestly unavailable.
- B6: Three exercises per chapter, hints and answers, five mini-project briefs and C capstone accessible.
- B7: No arbitrary learner code runs automatically.

## C — Assessments, progress and UX

- C1: 17 C lesson quizzes, 17 C chapter tests and 34-question final exam available.
- C2: Six question types, 70% passing, per-answer explanations, retakes and history work.
- C3: Studied and mastered states remain different; capstone review required.
- C4: Live Overview/My Progress now count 47 published chapters (18 Python + 17 C + 12 Logic), while preview tracks remain labeled.
- C5: C progress and assessment history persist across VS Code restarts; other progress unchanged.
- C6: Quizzes, exams and results open at the top; keyboard, navigator and copy controls work.
- C7: Dark/Light/System themes and Ollama Live/Fast Reliable modes still work.

## D — GitHub

- G1: Only intended Phase 3.5 files staged; staged diff and secrets checked.
- G2: Milestone 3.5 commit completed.
- G3: Pushed to origin/main and visible on the public GitHub repository.
- G4: Git status checked; no unintended tracked files or private databases committed.

Milestone 3.6 is NOT authorized by these verification steps.
