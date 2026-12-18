# Phase 3.6: strict C++20 execution gate after every previous milestone regression.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
Write-Host 'PHASE 3.6 - Running the complete previous-milestone regression chain' -ForegroundColor Cyan
& powershell -NoProfile -ExecutionPolicy Bypass -File '.\scripts\test-phase3-5.ps1'
if ($LASTEXITCODE -ne 0) { throw 'An earlier milestone regression failed. Phase 3.6 is NOT verified.' }
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Missing existing .venv Python interpreter.' }
Write-Host 'PHASE 3.6 - C++ chapters, examples, glossary, exams and capstone inventory' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-6-content.py'
if ($LASTEXITCODE -ne 0) { throw 'C++ content inventory FAILED. Do not install or commit.' }
# C++ compiler verification is a mandatory release gate, not a warning or skip.
$compiler = Get-Command g++ -ErrorAction SilentlyContinue
if ($null -eq $compiler) { throw 'Missing g++. Install MSYS2 UCRT64 GCC and add C:\msys64\ucrt64\bin to PATH before preflight.' }
Write-Host 'PHASE 3.6 - STRICT GCC C++20: compiling and executing all 54 programs and capstone' -ForegroundColor Cyan
& $python '.\scripts\check-phase3-6-content.py' '--compile' '--compiler' 'g++'
if ($LASTEXITCODE -ne 0) { throw 'C++20 GCC example/CLI/capstone verification FAILED. Phase 3.6 is NOT verified.' }
# If Clang is present, independently verify the code with a second compiler.
if ($null -ne (Get-Command clang++ -ErrorAction SilentlyContinue)) {
    Write-Host 'PHASE 3.6 - Optional independent Clang C++20 verification' -ForegroundColor Cyan
    & $python '.\scripts\check-phase3-6-content.py' '--compile' '--compiler' 'clang++'
    if ($LASTEXITCODE -ne 0) { throw 'Clang C++20 examples FAILED; Phase 3.6 is NOT verified.' }
} else { Write-Host 'NOT VERIFIED ON THIS MACHINE: optional Clang C++20 independent compilation (GCC verification required and completed).' -ForegroundColor Yellow }
& node '.\scripts\check-phase3-6-module-paths.cjs'
if ($LASTEXITCODE -ne 0) { throw 'C++ module import/casing/syntax check FAILED.' }
Write-Host 'PHASE 3.6 - Final frontend tests, TypeScript/Vite, security and VSCE packaging' -ForegroundColor Cyan
& npm test
if ($LASTEXITCODE -ne 0) { throw 'React/Vitest/TypeScript tests FAILED.' }
& npm run build
if ($LASTEXITCODE -ne 0) { throw 'Full extension TypeScript/Vite build FAILED.' }
& npm audit
if ($LASTEXITCODE -ne 0) { throw 'npm audit FAILED.' }
& npx --no-install vsce ls
if ($LASTEXITCODE -ne 0) { throw 'VSCE package file inventory FAILED.' }
Write-Host 'PASS: Full Phase 3.6 regression and GCC C++20, build, audit and packaging verification completed.' -ForegroundColor Green
Write-Host 'STILL REQUIRED: manual VS Code verification, learner persistence checks, user-reviewed Git commit and push.' -ForegroundColor Yellow
