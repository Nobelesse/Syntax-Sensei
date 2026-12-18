# Phase 3.7 complete Java 17+ course — mandatory full integration and real Java compilation.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
Write-Host 'PHASE 3.7 - Running all previous milestone regression tests and compiler checks' -ForegroundColor Cyan
& powershell -NoProfile -ExecutionPolicy Bypass -File '.\scripts\test-phase3-6.ps1'
if($LASTEXITCODE -ne 0){throw 'Previous milestone regression FAILED; Java milestone NOT verified.'}
$python=Join-Path $projectRoot '.venv\Scripts\python.exe'
if(-not (Test-Path -LiteralPath $python -PathType Leaf)){throw 'Missing Python .venv; Java milestone NOT verified.'}
Write-Host 'PHASE 3.7 - Java chapter, example, glossary, project and examination inventory' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-7-content.py'
if($LASTEXITCODE -ne 0){throw 'Java content inventory FAILED.'}
if(-not (Get-Command javac -ErrorAction SilentlyContinue) -or -not (Get-Command java -ErrorAction SilentlyContinue)){
    throw 'Java Development Kit 17+ required. Install a compatible JDK, ensure javac/java on PATH, then repeat. Main project must not be installed.'
}
Write-Host 'PHASE 3.7 - STRICT javac --release 17: compile and execute all 54 examples, capstone + CLI' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-7-content.py' '--compile'
if($LASTEXITCODE -ne 0){throw 'Java 17 source/output/capstone verification FAILED; Java milestone NOT verified.'}
Write-Host 'PHASE 3.7 - TS/TSX module-case and syntax gate' -ForegroundColor Cyan
& node '.\scripts\check-phase3-7-module-paths.cjs'
if($LASTEXITCODE -ne 0){throw 'Java TypeScript syntax or module path gate FAILED.'}
Write-Host 'PHASE 3.7 - Final frontend, TypeScript/Vite, security and VSCE packaging' -ForegroundColor Cyan
& npm test
if($LASTEXITCODE -ne 0){throw 'React/Vitest or TypeScript webview FAILED.'}
& npm run build
if($LASTEXITCODE -ne 0){throw 'Full TypeScript/Vite build FAILED.'}
& npm audit
if($LASTEXITCODE -ne 0){throw 'npm audit FAILED.'}
& npx --no-install vsce ls
if($LASTEXITCODE -ne 0){throw 'VSCE asset inventory FAILED.'}
Write-Host 'PASS: Phase 3.7 complete regression + Java17 compilation, React, TypeScript, Vite, audit and VSCE.' -ForegroundColor Green
Write-Host 'Still required: manual course/progress/theme/Ollama verification, Git diff and push.' -ForegroundColor Yellow
