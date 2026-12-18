# Java 17+ Capstone Reference — Offline Student Records and Analytics

**Independent learner project:** This is a transparent reference implementation, not an automatic course-completion award. Learners should implement the assignment themselves and pass a reviewed rubric before completion.

## Requirements
- Validated student model (positive unique IDs, nonblank names, scores 0–100).
- Add, query, update, remove; sorted deterministic records.
- Average and ranking; handle empty input safely.
- Durable local storage with an explicit format version and safe file-replacement strategy.
- CSV export with correct escaping for quotes and commas.
- Recover from invalid user input without destroying saved records.
- Separate domain model, repository, CLI and automated tests.

## Run on Windows PowerShell (JDK 17 or later)

```powershell
$dir = Join-Path $env:TEMP 'ss-java-capstone-build'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
javac --release 17 -encoding UTF-8 -d $dir .\examples\java_capstone\Student.java .\examples\java_capstone\StudentRepository.java .\examples\java_capstone\StudentCli.java .\examples\java_capstone\StudentRepositoryTest.java
if ($LASTEXITCODE -ne 0) { throw 'Capstone compilation failed' }
java -cp $dir StudentRepositoryTest
if ($LASTEXITCODE -ne 0) { throw 'Capstone tests failed' }
# Optional interactive application (saves a file where you choose):
java -cp $dir StudentCli "E:\Projects\Syntax-Sensei\my-java-students.txt"
```

## Manual review rubric (100 points)
- Validation and safety: 25
- Correct collections, methods and domain design: 20
- Reliable persistence and CSV: 20
- Automated edge-case tests: 20
- CLI usability, documentation, and explanation: 15

This reference executable is never launched automatically by the VS Code course. The learning engine records completed chapters and assessment results separately from capstone review.
