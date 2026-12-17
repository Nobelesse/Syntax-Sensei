# Python Phase 3.4 — Applied capstone reference project

This reference is provided to demonstrate the **offline Student Records & Analytics Manager** project. It uses the Python standard library only. It is not run automatically by Syntax-Sensei. You can write your own solution first, then compare it with this reference.

From the root of your Syntax-Sensei project, after installing the patch:

```powershell
.\.venv\Scripts\python.exe .\examples\python_capstone\student_records.py --db .\examples\python_capstone\practice.sqlite3 init
.\.venv\Scripts\python.exe .\examples\python_capstone\student_records.py --db .\examples\python_capstone\practice.sqlite3 add 1 Asha
.\.venv\Scripts\python.exe .\examples\python_capstone\student_records.py --db .\examples\python_capstone\practice.sqlite3 score 1 Math 92
.\.venv\Scripts\python.exe .\examples\python_capstone\student_records.py --db .\examples\python_capstone\practice.sqlite3 summary
.\.venv\Scripts\python.exe -m unittest discover -s examples/python_capstone -v
```

The exported CSV refuses overwriting existing files. The student database file is local and must not be committed to Git. Add `examples/python_capstone/*.sqlite3` to `.gitignore` if you choose to keep a practice database there.

**Capstone review is manual:** running this example and passing the course exam does not by itself produce course completion or an external certificate. The course includes a weighted rubric and critical requirements for evaluating the learner's independent implementation.
