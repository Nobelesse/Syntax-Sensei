# Final project reference — Offline Student Records & Analytics Manager (Base R)

This is a **reference**, not automatic evidence that a learner completed the project. The learner must produce their own solution and receive a rubric-based review. `source('student_records.R')` defines functions only; it never runs a CLI or modifies an existing database.

Run with R 4.2+ from this directory:

```powershell
Rscript --vanilla test_student_records.R
Rscript --vanilla student_cli.R
```

The pure repository functions validate integer IDs, grades, names and group labels. The storage function stages an RDS write and backs up any previous destination before replacement. CSV export uses UTF-8 and omits row names. The CLI is optional and reads only when executed as the entry file. The test script writes only into a newly created temporary folder.

## Manual review rubric

Correctness 30%; input/data validation 25%; persistence and recovery 20%; independent test coverage 15%; documentation/usability 10%. **Critical failures** include deleting or replacing valid existing learner data, silently importing a corrupt file, or claiming course completion from the final exam alone.
