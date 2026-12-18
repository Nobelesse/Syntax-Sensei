# Phase 3.7 — Complete Java 17+ Offline Course

Release candidate based on the accepted Phase 3.6 GitHub commit `49e9a1ec146cc1b853954d316232b7d4821e5512`.

## What is published

The catalog's *existing approved titles* are preserved:
1. Environment and Execution
2. Language Basics
3. Control Flow
4. Arrays and Strings
5. Methods and Recursion
6. Classes and Objects
7. Object-Oriented Principles
8. Advanced Object Design
9. Exceptions
10. Generics
11. Collections
12. Functional Java
13. Files and Data
14. Multithreading
15. Persistence
16. Build and Testing
17. Advanced Core and Performance
18. Capstone Engineering

Each chapter has five substantial theory topics, three original runnable `public class Main` Java 17+ programs with independently verified expected stdout, line-specific Explain This, 8 chapter concepts, three progressive exercises with hints and reference answers, and an offline lesson quiz and chapter test. The final examination has 36 questions and 70% passing threshold. There are six chapter-linked mini-projects and a Java Student Records & Analytics capstone reference project.

The capstone reference implements immutable Java records, collections, validation, safe local versioned storage, CSV escaping, analytics, CLI and tests. **No Java learner code runs automatically** and **no course completion is automatically granted by the capstone reference or final exam**. Future universal final-project submission/review requires separate authorization.

## Integration

- Preserves the prior Python 18, C 17, C++ 18, Programming Logic 12, and introductory-track previews.
- **83 published chapter units** (18 Python + 17 C + 18 C++ + 18 Java + 12 Logic), distinct from 12 technology-track course previews.
- Adds 37 reviewed Java assessments to the existing 146, for **183 total** (including 12 introductory preview quizzes).
- Reuses existing SQLite study-progress, visits and attempt-history storage, with Java IDs isolated. Does not drop or reset tables.
- Mastery requires a studied chapter marker and a passing chapter test; final exam passed does not imply capstone completed.
- Course Academy provides Java chapter navigator, syntax explanations, examples, exercises, quiz/test/final navigation and scroll resets; Overview/My Progress reflects real Java activity.
- AI Chat/Explain/Debug/Hint, offline Ollama integration, existing navigation, dark/light/system themes and legacy lessons are preserved.

## Quality release requirements

1. Validate hashes against the accepted Phase 3.6 commit; refuse unknown modifications or new-file collisions.
2. Run **mandatory disposable-copy Windows preflight** with unchanged Git HEAD; require JDK 17+ with `javac --release 17` and the already required GCC C++20 tools for previous regression.
3. Run previous Phase 1–3.6 chain, Python pytest, React/Vitest, extension & webview type-check, Vite build, npm audit, VSCE inventory, case-aware TS imports, Java 17 compiler tests on all 54 programs and reference capstone.
4. Only a success receipt allows the actual install; the install backs up existing source and validates each output hash.
5. Complete manual UI/learner persistence/theme/AI/assessment/scroll checks, review staged Git diff and push.

Testing not performed in the builder's environment: actual Windows PowerShell, full React/Vitest, TypeScript types/Vite, npm audit, VSCE. Do not claim these passed before the user's Windows preflight report.

## Security and data safety

Source-only package; no learner DB, secrets, API keys, node_modules or Python environment. Strict IDs and length limits, no arbitrary source execution by the course UI. Python/content inventories and examples execute only bundled, reviewed samples in disposable temp directories. Rollback refuses to overwrite edited files and never removes SQLite history or Git commits.

## Future final-project engine

A shared learner-submitted project workflow for all 12 tracks (rubrics, artifacts, safe checks and independent review) is **planned for a separately authorized future milestone**. These capstone references are stepping stones, not that universal submission system.
