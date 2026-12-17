# Syntax-Sensei Milestone 3.5 — complete local regression, build and C content verification.
# This script does NOT apply a patch or modify learner progress.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
Write-Host 'PHASE 3.5 - Running the full Phase 1-3.4 regression chain' -ForegroundColor Cyan
& powershell -NoProfile -ExecutionPolicy Bypass -File '.\scripts\test-phase3-4-live-progress.ps1'
if ($LASTEXITCODE -ne 0) { throw 'Prior milestone regression failed. Phase 3.5 is NOT verified.' }
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Missing .venv Python interpreter.' }
Write-Host 'PHASE 3.5 - C chapter, example and assessment inventory' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-5-content.py'
if ($LASTEXITCODE -ne 0) { throw 'C content inventory failed.' }
$compiler = Get-Command gcc -ErrorAction SilentlyContinue
if ($null -ne $compiler) {
    Write-Host 'PHASE 3.5 - GCC C17 compilation and execution of all 51 examples + capstone' -ForegroundColor Cyan
    & $python '.\scripts\check-phase3-5-content.py' '--compile' '--compiler' 'gcc'
    if ($LASTEXITCODE -ne 0) { throw 'C examples or capstone compiler test failed.' }
} else {
    Write-Host 'NOT VERIFIED on Windows: GCC is unavailable. C17 examples were GCC/Clang-checked during package preparation.' -ForegroundColor Yellow
}
Write-Host 'PHASE 3.5 - Explicit final React/Vitest and TypeScript/Vite verification' -ForegroundColor Cyan
& npm test
if ($LASTEXITCODE -ne 0) { throw 'Final React/Vitest or webview TypeScript tests failed.' }
& npm run build
if ($LASTEXITCODE -ne 0) { throw 'Final TypeScript/Vite build failed.' }
& npm audit
if ($LASTEXITCODE -ne 0) { throw 'Final npm security audit failed.' }
& npx --no-install vsce ls
if ($LASTEXITCODE -ne 0) { throw 'VSCE packaging inventory failed.' }
Write-Host 'PASS: Phase 3.5 regression, frontend build, npm audit and VSCE checks passed in this environment.' -ForegroundColor Green
Write-Host 'STILL REQUIRED: Manual VS Code acceptance, learning-progress/database check, and user-reviewed Git commit/push.' -ForegroundColor Yellow
