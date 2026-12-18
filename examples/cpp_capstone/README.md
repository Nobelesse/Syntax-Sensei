# Syntax-Sensei C++20 capstone: Student Records and Analytics

A reference **offline** solution; it does **not** access Syntax-Sensei learner data or SQLite.

## Required functionality

Maintain unique positive IDs, validated ASCII names (1–60 characters excluding pipes/backslashes/control bytes), grades 0–100, list/find/update/delete, averages, and a portable versioned text format. Loading malformed data must not partially mutate the collection. Error cases must be handled.

## GCC C++20 commands

```powershell
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror examples/cpp_capstone/student_records.cpp examples/cpp_capstone/test_student_records.cpp -o cpp-test.exe
.\cpp-test.exe
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror examples/cpp_capstone/student_records.cpp examples/cpp_capstone/cli.cpp -o cpp-cli.exe
.\cpp-cli.exe
```

The CLI accepts `add <id> <grade> "Student Name"`, `list`, `average`, `save`, `load`, or `quit`. Files are saved in the CLI working directory.

## Human review

Inspect robust error handling, ownership and value semantics, code clarity, invalid file tests, output correctness, safe data handling and independent capstone rubric. A passed final exam does not automatically award this capstone.
