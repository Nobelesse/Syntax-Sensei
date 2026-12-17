# Phase 3.4 Follow-up — Live Learning Tracker & Quiz Start Position (Fix 03)

## User feedback addressed

1. Overview was hard-coded to the three old Phase 1 Python preview lessons (`0/3`).
2. My Progress reported only those preview lessons instead of current learning across published tracks.
3. Transitioning from a long chapter to a quiz left the document scrolled near the bottom, obscuring question 1.

## Actual functionality added

- **Overview** now displays studied chapters from the published **18-chapter Python and 12-chapter Programming Logic** courses, chapter mastery, saved assessment attempts, and resume-last-learning entry. It no longer misrepresents the old 3-lesson preview as the entire platform.
- **My Progress** shows one panel per 12 approved technology tracks, plus Programming Logic, with correct availability labels. Eleven technology courses currently contain *introductory previews only*, which are not counted as complete 18-chapter courses. The original three Python preview lessons remain separately accessible.
- **Saved learning location** records chapters, track visits, reviewed preview lessons, legacy lessons and started assessments in a small local SQLite `learning_visits` table. The last visited item and recent activity can be reopened via Course Academy; no time-spent metrics are fabricated.
- **Real-time updates**: authenticated local VS Code bridge broadcasts updated progress to open webviews after saved chapter/lesson progress, submitted assessments and lesson visits. Opening Overview/My Progress requests a fresh backend summary. Existing scoring and mastery rules remain authoritative.
- **Quiz navigation**: the Course Academy scrolls to the beginning when entering the Assessment Center, and the Assessment Center resets to the start of a newly loaded attempt or results. Changing chapters also resets the reading viewport. Keyboard accessibility and reduced-motion preferences remain supported.

## SQLite safety

- On backend startup, `learning_visits` is created **additively** after a consistent SQLite online backup (`progress.sqlite3.pre-phase3-4-live-progress-*.bak`).
- Existing `lesson_progress`, `course_lesson_progress`, `assessment_attempts`, scores and saved progress are **not replaced or deleted**.
- Visits do not imply that a chapter was studied or mastered.
- Undoing a study marker does not erase exam history.
- Source rollback never deletes the new SQLite table or learner data.

## Installation

1. Close the Extension Development Host and stop the backend.
2. Extract the Fix 03 ZIP outside the working repository.
3. Run `powershell -ExecutionPolicy Bypass -File .\install-fix.ps1 -ValidateOnly` from the extracted package.
4. Only if all baseline and payload hashes pass, run `powershell -ExecutionPolicy Bypass -File .\install-fix.ps1`.
5. Record the exact `BACKUP:` path. Before the first modified backend launch, the SQLite upgrade will be backed up separately.
6. In `E:\Projects\Syntax-Sensei`, run `powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-4-live-progress.ps1`, `npm run build`, and `npm audit`.
7. Press F5 and test the Overview, My Progress, resume target, chapter-study change, assessment submission, theme switching and **scroll to question one** from the end of a Python or Logic chapter.
8. After all checks pass, inspect staged Git changes for secrets and private data, then commit/push the exact files from `file-manifest.json`.

## Acceptance notes

- Automated tests are supplementary: inspect the real UI and ensure all course labels distinguish *planned* versus *available*.
- On a fresh user profile, the first learning summary may correctly show zero studied chapters **out of 30 available**. This is not a failed persistence test.
- Current course progress measures studied chapters, **not** formally completed courses or time spent.
- The changed backend may produce an additional SQLite backup on first startup. Verify it before marking migration accepted.
- Existing full Phase 3.4 package Fix 01 (React import) and Fix 02 (WebviewRequest property) **must already be installed**. This patch validates those baselines.
- Phase 3.5 is not authorized.
