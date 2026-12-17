$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
Write-Host 'Phase 3.1: run the entire Phase 2 + Phase 3.1 regression suite.' -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase2.ps1
if ($LASTEXITCODE -ne 0) { throw 'Phase 3.1 automated/regression test suite failed.' }
Write-Host 'Checking shipped chapter and lesson inventory...' -ForegroundColor Cyan
$pythonExe = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExe)) { throw 'Python environment not found; run setup instructions for Phase 3.1.' }
& $pythonExe (Join-Path $projectRoot 'scripts\check-phase3-1-inventory.py')
if ($LASTEXITCODE -ne 0) { throw 'Course inventory validation failed.' }
Write-Host 'Phase 3.1 automated tests passed. Manual acceptance and GitHub review still required.' -ForegroundColor Green
