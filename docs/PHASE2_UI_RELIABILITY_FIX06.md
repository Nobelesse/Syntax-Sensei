# Phase 2 — UI & Reliability Fix 06

## Scope

- Improve the existing dark dashboard with CSS-only depth, an orbital animation, raised cards, refined gradients and focus states.
- Respect `prefers-reduced-motion`; no image downloads, cloud service, or additional npm packages.
- Preserve the existing Ollama, SQLite, lessons, progress, question map, chat formatting and copy buttons.
- If the local AI streaming transport produces an HTTP parse error, reset the partial display and retry once through the existing non-streaming local `/api/ai/chat` endpoint.
- Offer an explicit **Live** / **Reliable** response delivery selector in AI Sensei. A fallback answer can be slower but will not show duplicate text.

## Limitations

This targets the *streaming transport path* implicated by the screenshot. The exact upstream cause of `Parse Error: JS Exception` is not yet confirmed from a stack trace. If both streaming and reliable mode fail, inspect **View → Output → Syntax-Sensei**, and provide a screenshot or log. No external code files or private chat transcripts are collected.

## Verification

Run from `E:\Projects\Syntax-Sensei`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test-phase2.ps1
npm run build
npm audit
npx --no-install vsce ls
code .
```

In the Extension Development Host press F5, open AI Sensei, test **Live** and **Reliable** delivery with the locally installed model, and verify lessons, progress, copy buttons and question navigator remain usable.

## Rollback

The installer prints the exact backup directory. Close the Development Host and restore the four modified source files from that directory, preserving their relative paths, then rebuild with `npm run build`. Do not delete your project directory or database. Do not push to GitHub until functional tests and user acceptance pass.
