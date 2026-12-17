# Syntax-Sensei — Phase 3 Milestone 3.1: Universal Learning Engine

Status: IMPLEMENTATION CANDIDATE — NOT ACCEPTED UNTIL USER TESTS AND APPROVES.

## What is implemented
- 12 offline course catalog entries: Python, Java, C, C++, R, JavaScript, HTML, CSS, SQL, Excel, Power BI, Statistics.
- 220 **chapter outlines** (plus 12 shared Programming Logic chapters approved for later Milestone 3.2, not in the current interface).
- One **introductory preview lesson per track**, intentionally identified as a preview. Full courses are NOT implemented in 3.1.
- Lesson viewer with example, expected result, step-by-step explanation and exercise prompt.
- 36 **reviewed, offline** symbol/term explanations across the twelve preview lessons; only recognized glossary entries receive reviewed definitions. The complete 'Explain Anything' system is NOT implemented.
- Course-specific lesson completion stored in a NEW SQLite table (`course_lesson_progress`). **Existing** `lesson_progress` rows and Phase 2 Python preview remain untouched.
- An SQLite backup (`*.pre-phase3-1-*.bak`) is automatically created before creating the Phase 3.1 progress table.
- React UI supporting Dark, Light and System theme tokens; existing SS branding and Ollama AI remain unchanged.

## Backend APIs
- GET `/api/courses`
- GET `/api/courses/{course_id}`
- GET `/api/course-lessons/{lesson_id}`
- POST `/api/course-lessons/{lesson_id}/progress` with `{ "completed": true|false }`
- GET `/api/concept-lookup?course_id=python&term=print`

The existing `/api/bootstrap`, `/api/lessons/{id}/progress`, AI endpoints and theme preferences remain intact.

## Explicitly NOT shipped in 3.1
Complete course contents; shared logic lessons; quizzes, exams, scores, achievements, automatic code execution, workbook/DAX validation, AI-powered generic concept explanations, course completion certificates, cloud sync. Future milestones require individual approval.

## Tests
From `E:\Projects\Syntax-Sensei`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-1.ps1
npm audit
npx --no-install vsce ls
```

Expected on the established environment: **39 Python tests** (32 existing + 7 new) and **17 React tests** (14 existing + 3 new), TypeScript and Vite build pass; npm audit 0 findings. Results must be confirmed on the user's machine.

## Database and backups
SQLite remains in the VS Code extension's `globalStorageUri` folder as `progress.sqlite3`; never guess or delete that folder. The first Phase 3.1 startup creates an SQLite snapshot before applying the additive new table. The project patch installer separately backs up modified source files. Rollback **does not delete learner data**, including the new table.

## Important acceptance cases
1. Catalog lists exactly twelve approved tracks, with all chapter outlines and an explicit Preview label.
2. Lesson open and reviewed concept buttons work offline with Ollama stopped.
3. No other chapter incorrectly claims available lessons.
4. New course completion persists across F5 restart; Phase 2 Python completed lessons remain intact.
5. Theme switching and neon branding still work; AI Live and Fast Reliable still work.
6. Git diff reviewed, no `.venv`, `node_modules`, SQLite, secrets or generated binaries committed.
