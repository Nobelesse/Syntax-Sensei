# C17 Capstone — Offline Student Records Manager

A standalone, deliberately small C17 command-line application. The reviewed reference is **not** an automatic grade of any learner project.

## Files

- `student_records.h`: bounded data structures and public API.
- `student_records.c`: checked input, unique IDs, record lookup, average, save and load, and interactive CLI.
- `test_student_records.c`: deterministic assertions for valid/invalid records, duplicates, persistence, failed imports and preserving prior state after bad input.

## Compile and run

Install a C17 compiler such as GCC or Clang. On Windows, use a supported toolchain (e.g. MSYS2 GCC) and a PowerShell terminal where `gcc` is on PATH.

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -Werror student_records.c -o student_records
./student_records
```

Windows executables commonly use `student_records.exe` instead of `student_records`. To run tests:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -Werror -DSTUDENT_RECORDS_TEST student_records.c test_student_records.c -o student_records_test
./student_records_test
```

## Project review gates

Validate names (no `|`, controls, or overlong strings), grades from 0–100, positive unique identifiers, bounded capacity and input parsing. A failed load must leave the original records unchanged. Test file paths and permissions. Explain why untrusted `scanf` widths and unchecked array indices are dangerous. The included reference prioritizes demonstrable core concepts; it is not a production database or a substitute for OS-level transaction semantics.

Source files are for explicit learner study and compilation. Syntax-Sensei must not execute arbitrary learner-generated C code without separate consent and a reviewed isolation design.
