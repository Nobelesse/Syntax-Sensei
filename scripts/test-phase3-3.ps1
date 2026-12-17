# Phase 3.3 — full previous regressions plus independent assessment inventory.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Python virtual environment not found.' }
Write-Host 'Phase 3.3 — Full Python + React/Vitest + Vite regressions...' -ForegroundColor Cyan
& powershell -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\test-phase3-2.ps1')
if ($LASTEXITCODE -ne 0) { throw 'Full preceding regression suite failed.' }
Write-Host 'Phase 3.3 — Verify assessment question bank...' -ForegroundColor Cyan
& $python (Join-Path $root 'scripts\check-phase3-3-inventory.py')
if ($LASTEXITCODE -ne 0) { throw 'Assessment inventory verification failed.' }
Write-Host 'Phase 3.3 — Verify bundled assessment service files...' -ForegroundColor Cyan
$files = @(& npx --no-install vsce ls)
if ($LASTEXITCODE -ne 0) { throw 'VSCE file list failed.' }
$required = @('backend/app/assessment_bank.py','backend/app/assessment_storage.py',
  'dist/webview/index.html')
foreach ($file in $required) {
  if (-not ($files -contains $file)) { throw "Missing from VSCE package: $file" }
}
Write-Host 'PASS: Phase 3.3 automated checks complete. Manual Windows UI, persistence and Git acceptance still required.' -ForegroundColor Green
