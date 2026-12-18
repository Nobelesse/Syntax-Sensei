# Syntax-Sensei Phase 3.6 — Complete Modern C++20 course

## Published learning track

18 chapters exactly as approved in the Phase 3.0 catalog, 90 instructional sections, 54 **independently compiled/executed** C++20 code examples, 54 exercises, 144 local chapter concepts and 99 universal terms/symbols, six mini-project briefs and one substantial student-records capstone. Supports code copy, line explanations, output inspection, optional exercise hints/reference solutions, selection-based Explain This and explicitly unavailable/unreviewed terms. Works without Ollama.

## Assessment scope

18 five-question lesson quizzes + 18 fifteen-question chapter tests + one 36-question final exam (37 new). Passing score 70%. Previously published `cpp-intro-quiz` remains as a separate introductory preview. Incorrect answers show reviewed explanations; submitted histories, weak topics and attempts remain in the existing SQLite database. Mastery requires a studied marker **and** passing chapter test. Final exam success alone does not mark the capstone/course complete.

## Integrated progress

Overview/My Progress now include 18 Python + 17 C + 18 C++ + 12 Programming Logic = **65** full published chapter units. Nine remaining technology tracks keep introductory previews; there are 12 approved technology tracks and one separate Logic Foundation. Activity visits never imply study completion. Existing Python, C, Logic, themes, Ollama and legacy progress persist.

## Capstone

`examples/cpp_capstone/` contains an independently testable C++20 records library, validated CRUD, safe averages, versioned flat-file storage with reject-on-malformed atomic in-memory load, separate CLI and adversarial tests. `README.md` lists GCC commands. Users must independently create their own capstone solution; reviewed reference implementation is not an automatic course completion award.

## Releasing and rollback

The installer has source and payload SHA256 guards from the accepted Phase 3.5 GitHub commit `83312377b7b358d1752c130a75e3daa6fb7b18cd`; it refuses to install unless an on-Windows disposable-copy preflight passes and an unexpired receipt matches the package, repository location and Git HEAD. It copies only manifest-listed files, backs up all previously existing sources, and never touches learner SQLite files, `.venv`, `node_modules` or Git. Rollback refuses to overwrite developer edits and restores source only.

**An authoring-environment syntax check is not a substitute for Windows React/Vitest, TypeScript/Vite, actual PowerShell installer, npm audit or VSCE checks.** These must pass during the Windows preflight before real installation.

Phase 3.7 is NOT authorized.
