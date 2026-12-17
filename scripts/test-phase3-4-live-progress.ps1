# Phase 3.4 Live Progress + Assessment Scroll Fix 03
# Run from E:\Projects\Syntax-Sensei; no code changes are made by this script.
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))
Write-Host 'Running all prior Phase 3.4 regression tests, including live tracker tests...' -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase3-4.ps1
if ($LASTEXITCODE -ne 0) { throw 'Full Phase 3.4 regression suite failed.' }
Write-Host 'Checking npm dependency audit...' -ForegroundColor Cyan
npm audit
if ($LASTEXITCODE -ne 0) { throw 'npm audit failed.' }
Write-Host 'Checking VS Code packaging files...' -ForegroundColor Cyan
npx --no-install vsce ls
if ($LASTEXITCODE -ne 0) { throw 'VSCE packaging check failed.' }
Write-Host 'PASS: Complete Phase 3.4 Live Progress & Quiz Scroll Fix 03 regression checks.' -ForegroundColor Green
Write-Host 'Still required: manual UI/scroll acceptance, database backup verification and GitHub review.' -ForegroundColor Yellow
