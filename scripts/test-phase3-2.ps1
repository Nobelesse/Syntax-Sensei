# Syntax-Sensei Phase 3.2: explicit exit checking, no fragile inline Python -c.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Python .venv not found. See docs/INSTALL_WINDOWS.md.' }
Write-Host 'PHASE 3.2 — Complete Python, React/Vitest and TypeScript/Vite regression suite' -ForegroundColor Cyan
& powershell -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\test-phase2.ps1')
if ($LASTEXITCODE -ne 0) { throw 'Phase 1/2 and Phase 3 regression suite failed.' }
Write-Host 'PHASE 3.1 — Confirm existing course previews unchanged' -ForegroundColor Cyan
& $python (Join-Path $root 'scripts\check-phase3-1-inventory.py')
if ($LASTEXITCODE -ne 0) { throw 'Phase 3.1 catalog regression failed.' }
Write-Host 'PHASE 3.2 — Confirm full logic inventory and verified expected outputs' -ForegroundColor Cyan
& $python (Join-Path $root 'scripts\check-phase3-2-inventory.py')
if ($LASTEXITCODE -ne 0) { throw 'Phase 3.2 content and example verification failed.' }
Write-Host 'Security audit...' -ForegroundColor Cyan
& npm audit
if ($LASTEXITCODE -ne 0) { throw 'npm audit failed. Review dependencies before accepting.' }
Write-Host 'Checking actual VSCE package file inputs...' -ForegroundColor Cyan
$files = @(& npx --no-install vsce ls)
if ($LASTEXITCODE -ne 0) { throw 'VSCE file listing failed.' }
$required = @('backend/curriculum/logic_foundation.json', 'backend/app/logic_foundation.py', 'backend/app/logic_examples.py', 'backend/app/logic_progress.py', 'dist/webview/index.html')
foreach ($filename in $required) {
  if (-not ($files -contains $filename)) { throw "VSCE package is missing: $filename" }
}
Write-Host 'PASS: Phase 3.2 automated checks finished. Manual VS Code/UI review and GitHub verification are still required.' -ForegroundColor Green
