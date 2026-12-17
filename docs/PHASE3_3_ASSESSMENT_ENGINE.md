# Syntax-Sensei — Phase 3 Milestone 3.3: Universal Assessment Engine

Status: implementation candidate. **Requires user acceptance and Git verification.**

## What's implemented

- Fully offline, deterministic assessment bank and grading; Ollama is not called.
- 12 Programming Logic lesson quizzes (5 questions each), 12 logic chapter tests (15 questions each), and one Programming Logic final examination (36 questions).
- 12 introductory preview quizzes (5 questions each) for Python, Java, C, C++, R, JavaScript, HTML, CSS, SQL, Excel, Power BI and Statistics.
- 37 available assessments, **336 question placements** (some reviewed source questions are shared between quiz, test and final; not 336 distinct prompts).
- Multiple-choice, multiple-select (exact-match), true/false, fill blank, expected-result tracing and find-the-mistake questions.
- 70% pass threshold, saved historical attempts, detailed per-question answer explanations, retakes, best results, weak-topic tracking, and chapter mastery.
- Chapter mastery requires (a) studying the logic chapter and (b) passing its chapter test. Passing the final does **not** imply course completion: the capstone is not automatically evaluated.
- Immutable question/answer snapshots saved with each attempt so later bank revisions do not change old scores.
- Existing Phase 1/2/3.1/3.2 progress tables and data preserved. First launch migrates additively with a consistent SQLite backup `progress.sqlite3.pre-phase3-3-<timestamp>.bak` next to the existing progress database.
- UI uses the existing Course Academy and Logic Foundation; no separate "Learn Python" sidebar link is recreated.

### Explicit limits

- The remaining 12 courses currently contain only published introductory preview lessons. They do not yet have complete chapters, chapter exams, or course finals; those will be added during their approved course content milestones. Preview quiz passes are **not** course passes.
- This is objective deterministic grading, not AI assessment of arbitrary code or prose. Free-text input requires a matching answer after case/whitespace normalization.
- Question banks are deterministic and based on reviewed existing lesson/concept text. Their question wording and distractors are assembled from that content; domain/teaching quality needs user review. Retakes use distinct records but the same current question bank (not a randomized unlimited pool).
- Unsubmitted attempts are retained but their answer drafts are not autosaved; past **submitted** attempts have reviewable results.
- No formal certificate is awarded.

## API contracts

- `GET /api/assessments`: published assessment metadata (without answer keys).
- `GET /api/assessments/overview`: mastered chapters, best scores, weak topics, submitted attempt count.
- `GET /api/assessments/history`: recent submitted attempts; optionally `assessment_id`.
- `GET /api/assessments/{id}`: metadata for one published assessment.
- `POST /api/assessments/{id}/attempts`: starts a saved attempt and returns questions without answers or grading explanations.
- `GET /api/attempts/{attempt_id}`: returns pending questions or the submitted attempt with full review.
- `POST /api/attempts/{attempt_id}/submit` with `{"answers":{"question-id":"opt-0", "another-id":["opt-0","opt-1"]}}`: validates the attempted question set, grades and saves once. Duplicate submission returns HTTP 409. Unknown assessment/attempt returns 404, malformed answers 422.

### Backup & rollback

The ZIP's installer checks SHA-256 of every expected existing file, verifies all patch files and refuses unexpected source changes. `-ValidateOnly` changes nothing. It backs up the existing source files before installation and automatically restores them if a copy fails. The accompanying rollback script checks for edits after installation and restores only the exact backed-up source files; new files from this milestone are removed. **It does not delete or downgrade SQLite data**, and it does not perform Git actions.

Stop the backend and close the Extension Development Host before installation/rollback. Verify `BACKUP:` path from the installer. Never bypass hash mismatches. Keep your backup and Git history.

## Required verification

1. Run `powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-3.ps1` from project root. This runs previous full Python / React / build / npm audit / VSCE tests plus the Phase 3.3 question inventory check.
2. Verify UI for all assessment categories, start, multiple-answer inputs, incomplete-submission warning, scoring, explanations, retakes, and history review after VS Code restart.
3. Verify that the reviewed content doesn't disclose answers **within an active assessment**. Lessons themselves can naturally discuss the same concepts.
4. Confirm chapter mastery only appears after marking the chapter studied and passing the corresponding chapter test. Unmarking studied must revoke mastery display but not delete historic test scores.
5. Confirm no Ollama connectivity is needed for quizzes and no existing Python/AI/theme/progress function regresses.
6. Review `git diff --cached`, commit only intended source files, push `origin/main`, verify commit visible on GitHub.

**Next milestone 3.4 — Full Python course — remains unauthorized without explicit separate approval.**
