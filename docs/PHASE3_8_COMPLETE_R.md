# Syntax-Sensei Phase 3.8 — Complete R Programming Course

**Release candidate.** Installation must pass the Windows disposable-copy preflight before any project source is changed. Phase 3.9 is not authorized.

## Scope and teaching approach

This milestone publishes **17 complete Base R chapter units** from Getting Started through a capstone. The approved catalog order is preserved. Each chapter contains five substantive theory sections, three self-contained R scripts with explicit expected stdout and per-line rationale, three ascending-difficulty exercises (hint, reference solution, review notes), six chapter-specific glossary concepts, five-question offline lesson quiz and fifteen-question offline chapter test. The independent 34-question final exam uses the existing 70% passing threshold.

- 17 chapters; 85 theory sections; 51 examples; 51 exercises; 102 contextual symbols and 71 global entries; six mini-project briefs.
- Course title, progression and source of truth: `backend/curriculum/r_course.json`.
- Backend: `backend/app/r_curriculum.py`, `r_assessments.py`, assessment catalog, study persistence and learning tracker.
- Frontend: `webview/src/RCourse.tsx` and `r-course.css` through Course Academy; `AssessmentCenter` displays all 35 R assessments. Existing chapter-scroll and assessment-scroll resets preserved.
- SQLite chapter study, scored attempt history and mastery reuse existing schema. Opening a chapter is **not** studying/mastery; submitted exam is **not** automatic course/capstone completion. User code is not automatically executed.
- Published full chapter progress now includes Python 18, C 17, C++ 18, Java 18, R 17 and Logic 12 = **100**; seven unfinished tracks remain introductory previews. Old Python fundamentals and all legacy progress remain accessible.
- The independently reviewed reference capstone is a **Base R Student Records & Analytics CLI**: validated CRUD, group summary, RDS persistence, CSV export, independent rubric and tests. The user-submitted Universal Final Project System is a separate future milestone and is not falsely marked complete here.

## Scope limitations and validation integrity

All R example/output claims are **conditional** on a successful Windows preflight that actually invokes `Rscript --vanilla` on each bundled example in a disposable folder, comparing stdout byte-for-byte after newline normalization and failing on stderr or nonzero exit. The required minimum is R 4.2+ with base/recommended packages. No network or third-party R package installation is required. The R capstone tests are run by the same gate. The full Windows preflight also runs all prior Phase 1–3.7 tests, Python/React checks, real TypeScript/Vite build, npm audit, and VSCE asset inventory. Preflight does not install the milestone in the live project or touch existing SQLite learner data.

Manual acceptance is still necessary for educational quality, offline UI, accessibility, theme compatibility, AI modes, saved progress and GitHub verification.

**Phase 3.9 remains unauthorized.**
