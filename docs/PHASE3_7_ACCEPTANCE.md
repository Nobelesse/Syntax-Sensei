# Phase 3.7 acceptance criteria — Complete Java Course

Unchecked or not observed = **NOT PASSED / NOT CONFIRMED**. Keep Milestone 3.7 open until every required check and the user's educational-quality review pass; do not begin 3.8 without explicit authorization.

## A. Release and automated quality
- A1 ZIP extracted and SHA-256 verified
- A2 `install-fix.ps1 -ValidateOnly` passed; actual source unchanged
- A3 Mandatory Windows scratch-copy preflight passed and valid receipt created
- A4 Real install passed; backup path recorded
- A5 101 backend Python tests passed
- A6 47 React/Vitest tests passed
- A7 Full extension/webview TypeScript check and Vite build passed
- A8 Java inventory and all 54 exact-output examples passed with `javac --release 17`
- A9 Java capstone 20 reference tests and CLI smoke check passed
- A10 Prior Python/C/C++/Logic tests and C/C++ compiler checks passed
- A11 npm audit zero vulnerabilities
- A12 VSCE asset listing includes Java modules and course data
- A13 Post-install regression suite passed

## B. Java course learning and project quality
- B1 Java in Course Academy; exact 18 titles and course navigation
- B2 All 90 theory sections detailed, technically accurate and beginner-friendly
- B3 54 runnable examples with exact outputs and useful code walkthroughs
- B4 Explain This symbols, keywords and line explanations accurate
- B5 Unknown selections receive honest unavailable explanations
- B6 Exercises: difficulty, hints and solutions all work
- B7 Six mini-projects visible at the relevant chapters
- B8 Capstone brief, review rubric, tested reference code and CLI usable
- B9 Chapter/quiz navigation resets scroll to start
- B10 No user Java code runs automatically, no fake completion badge

## C. Exams, mastery and preservation
- C1 18 Java five-question lesson quizzes work
- C2 18 Java fifteen-question tests work
- C3 36-question Java final exam works
- C4 Scoring, six question types, 70% pass, review explanations and retakes work
- C5 Studied and mastered are separate; Java progress survives restart
- C6 Final exam does not award capstone automatically
- C7 Overall 83 full chapters, all 12 tracks, 8 remaining previews, accurate recent activity
- C8 Python/C/C++/Logic progress/assessments remain intact
- C9 AI Live/Reliable, Dark/Light/System, keyboard, copy/navigation remain functional
- C10 Local SQLite learner history preserved and offline operation works

## G. GitHub acceptance
- G1 Intended source files only staged, no secrets/databases
- G2 Diff/check reviewed and no extraneous files
- G3 Commit done after functional satisfaction
- G4 Push to origin/main successful
- G5 GitHub contains the new Java course and actual commit verified

## Error reporting

Paste the first failing command/error and screenshot if a UI issue; leave failed/untested boxes unchecked. Do not force the installer or bypass a preflight gate. The user must explicitly approve 3.8 separately after acceptance.
