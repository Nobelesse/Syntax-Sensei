# Phase 3 Milestone 3.2 — Programming Logic Foundation

Status: **implementation prepared; local Windows verification and user acceptance required**.

## What is included

- 12 offline, reviewed beginner-to-core chapters, IDs `logic-01` to `logic-12`.
- 48 educational concept sections; 4 objectives per chapter.
- 24 pseudocode examples with line-by-line traces and deterministic expected-output checks; reference implementations are in `backend/app/logic_examples.py` and are **not** used to execute learner code.
- 12 distinct, accessible SVG decision-flow diagrams with plain-language alternatives.
- 36 exercises (beginner/intermediate/advanced in every chapter), revealable hints and reference responses.
- 24 optional self-check questions, with revealed explanations, **not scored assessments**.
- 72 chapter-scoped, reviewed symbols/terms showing their names, meanings, examples and common mistakes.
- Mark chapter as **studied**; persist to the existing additive `course_lesson_progress` table with `course_id='logic'`.
- Consistent SQLite backup beside `progress.sqlite3` before the first Phase 3.2 studied-marker write (`.pre-phase3-2-*.bak`).

## What is not included

- Phase 3.3 grading and assessment engine, formal chapter mastery, certificates or final exam.
- Full beginner-to-advanced courses in 12 other tracks: these remain Phase 3.1 previews and later planned milestones.
- Universal AI explanation of arbitrary selected text: only the 72 reviewed, scoped offline concepts are supported for this foundation. Unknown terms are not misrepresented as reviewed definitions.
- Automatic execution of arbitrary learner code; pseudocode is learning content, not executable source.

## Compatibility design

- Phase 3.1 12-track preview catalog, its 220 approved chapter outlines, 12 preview lessons and 36 reviewed preview terms are unmodified.
- Existing Phase 1/2 Python preview progress remains separate and intact.
- No changes to `package.json`, dependencies, themes, AI/Ollama streaming, keyboard commands, or backend database schema.
- New API: `GET /api/logic`, `GET /api/logic/{logic-01..12}`, `POST /api/logic/{id}/progress`, and `GET /api/logic-concept?chapter_id=...&term=...`.
- Open **Course Academy → Programming Logic Foundation**. Local backend and packaged content work offline.
- Some old Phase 3.1 catalog metadata still says shared logic was planned in Phase 3.2 for backward compatibility; the new Logic Foundation page and API indicate availability.

## Acceptance and testing

Run from `E:\Projects\Syntax-Sensei` in Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-2.ps1
```

Checks run Phase 1/2/3 Python tests (expected **47**), React/Vitest (expected **20**), TS checks/Vite build, Phase 3.1 inventory, Phase 3.2 inventory, npm audit, VSCE file inclusion. Review every manual feature: all 12 chapters, symbols, flowcharts, hints, examples, undo and persistence, old Python progress, themes, Ollama/live/reliable, question navigator and copy.

The standalone inventory test is:

```powershell
.\.venv\Scripts\python.exe .\scripts\check-phase3-2-inventory.py
```

Report any failing output. Do **not** tick a test if it has not actually passed. Phase 3.3 remains unapproved.
