# Phase 3.8 — R 4.2+ offline curriculum; strict all-prior regression and real Rscript execution.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
$python=Join-Path $root '.venv\Scripts\python.exe'
if(-not (Test-Path -LiteralPath $python -PathType Leaf)){throw 'Missing Python .venv; R course NOT verified.'}
Write-Host 'PHASE 3.8: full Phase 1-3.7 regressions...' -ForegroundColor Cyan
& powershell -NoProfile -ExecutionPolicy Bypass -File '.\scripts\test-phase3-7.ps1'
if($LASTEXITCODE -ne 0){throw 'Previous milestone regressions FAILED. Phase 3.8 NOT verified.'}
Write-Host 'PHASE 3.8: complete Python regression suite and R inventory...' -ForegroundColor Cyan
& $python -m pytest -q backend/tests
if($LASTEXITCODE -ne 0){throw 'Phase 3.8 backend Python tests FAILED.'}
& $python '.\scripts\check-phase3-8-content.py'
if($LASTEXITCODE -ne 0){throw 'R inventory FAILED.'}
Write-Host 'PHASE 3.8: mandatory real Rscript 4.2+ execution of all 51 R examples and capstone' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-8-content.py' '--execute'
if($LASTEXITCODE -ne 0){throw 'R execution/output/capstone FAILED. No release approval.'}
Write-Host 'PHASE 3.8: exact-case TypeScript/TSX module syntax and imports...' -ForegroundColor Cyan
& node '.\scripts\check-phase3-8-module-paths.cjs'
if($LASTEXITCODE -ne 0){throw 'TypeScript syntax/module-path gate FAILED.'}
Write-Host 'PHASE 3.8: React/Vitest, actual TS/Vite build, npm audit and VSCE...' -ForegroundColor Cyan
& npm test
if($LASTEXITCODE -ne 0){throw 'React/Vitest or TS webview FAILED.'}
& npm run build
if($LASTEXITCODE -ne 0){throw 'Extension TypeScript/Vite build FAILED.'}
& npm audit
if($LASTEXITCODE -ne 0){throw 'npm audit FAILED.'}
& npx --no-install vsce ls
if($LASTEXITCODE -ne 0){throw 'VSCE packaging inventory FAILED.'}
Write-Host 'PASS: Phase 3.8 complete Windows verification, Rscript 51 examples and capstone, Python, React, TypeScript/Vite, audit and VSCE.' -ForegroundColor Green
Write-Host 'Still required: manual UI, data persistence, themes, Ollama and GitHub acceptance.' -ForegroundColor Yellow
