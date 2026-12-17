$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
Write-Host 'PHASE 3.4 - Complete offline Python course and previous regressions'
& powershell -NoProfile -ExecutionPolicy Bypass -File '.\scripts\test-phase3-3.ps1'
if($LASTEXITCODE -ne 0) { throw 'Previous milestone regression suite failed.' }
$python=Join-Path (Get-Location) '.venv\Scripts\python.exe'
if(-not(Test-Path -LiteralPath $python)){throw 'Project Python virtual environment is missing.'}
& $python '.\scripts\check-phase3-4-content.py'
if($LASTEXITCODE -ne 0){throw 'Python content inventory or example execution failed.'}
& npm audit --audit-level=low
if($LASTEXITCODE -ne 0){throw 'npm security audit failed.'}
& npx --no-install vsce ls
if($LASTEXITCODE -ne 0){throw 'VSCE packaging input check failed.'}
Write-Host 'PASS: Phase 3.4 complete test suite.'
