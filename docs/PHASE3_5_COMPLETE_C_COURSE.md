# Syntax-Sensei Phase 3.5 — Complete C17 Learning Track

**Milestone 3.5 is independently authorized; Milestone 3.6 remains unauthorized.**

## Implemented scope

The C programming course is located under **Course Academy → C**, using the existing Phase 3 framework. It contains 17 reviewed chapter units, 85 in-depth lesson sections, 51 GCC/Clang-verifiable standalone C17 examples with line-by-line explanations and exact stdout, 51 progressively tiered exercises, 102 chapter-specific and 111 reusable symbol/term definitions, five mini-project briefs and one reference C17 CLI capstone. Assessments include 17 lesson quizzes (five questions), 17 chapter tests (15 questions) and one 34-question final exam; chapter mastery requires both studied and a passing test. Final course completion is not automatically awarded; independent capstone review is required.

Chapter progression: C introduction, types, operators, control flow, functions, arrays, strings, pointers, dynamic memory, structures/unions, files, preprocessor, memory correctness, data structures, function pointers/advanced patterns, testing/build tools, and capstone.

The example code is provided for **manual, user-controlled** execution. No learner source code is run automatically by the extension. Explanations are reviewed local text; unknown terms produce an unavailable message rather than an AI-generated false attribution.

## Data protection and regressions

Progress reuses existing Phase 3 SQLite course-progress and assessment-attempts structures; no destructive migrations or course resets are performed. The live tracker now includes 18 Python, 17 C, and 12 Programming Logic chapters as **47 published chapter units**. The remaining 10 tracks show introductory-preview status. Legacy Python 3-lesson preview and its records are preserved separately. Old assessment IDs and attempts remain stable.

## C capstone

`examples/c_capstone` contains a C17 student-records CLI and independent test harness, and its README includes compilation commands and reviewed project requirements. The reference implements bounded records, unique IDs, validation, find/list, numeric averages, file export/import, and rejection of malformed file data without overwriting existing in-memory records. Passing the course final does not imply independent capstone acceptance.

## Verification policy

Backend regression and Linux GCC/Clang content execution were run during preparation, but **the full Windows PowerShell/TypeScript/Vite/Vitest/npm audit/VSCE pipeline could not be run in the preparation environment**. A Windows disposable-copy preflight is therefore a mandatory gate before modifying the real project. `preflight-release.ps1` copies only source/configuration (no Git history, installed packages or learner databases), links local dependency directories for testing, applies the guarded patch to the disposable copy, runs the complete regression, and writes a preflight receipt only on success. Failed preflight blocks the real installer without modifying project source. Hash-based `-ValidateOnly` can be run independently, without a receipt.

Do not ignore preflight failures or force installation. The installer validates all file hashes, backs up modified files, and supports guarded rollback. Git staging, commit and push must be performed manually only after acceptance.
