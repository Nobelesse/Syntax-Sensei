$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
Write-Host 'Phase 3.1: run the entire Phase 2 + Phase 3.1 regression suite.' -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase2.ps1
if ($LASTEXITCODE -ne 0) { throw 'Phase 3.1 automated/regression test suite failed.' }
Write-Host 'Checking shipped chapter and lesson inventory...' -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -c 'from backend.app.course_engine import catalog; d=catalog(); assert len(d["courses"])==12; assert sum(len(x["chapters"]) for x in d["courses"])==220; assert len(d["lessons"])==12; print("12 tracks; 220 chapter outlines; 12 preview lessons")'
if ($LASTEXITCODE -ne 0) { throw 'Course inventory validation failed.' }
Write-Host 'Phase 3.1 automated tests passed. Manual acceptance and GitHub review still required.' -ForegroundColor Green
