# Syntax-Sensei — Phase 2 Branding, Studio UI & Theme Fix 10

## Scope
- Adds new neon cyan-to-purple SS monogram artwork and updates the VS Code activity-bar icon.
- Rebuilds the Overview dashboard into a coder-focused studio with code window, feature/quick-action cards, clearer navigation, and restrained hover glows.
- Adds Dark, Light (soft off-white), and System appearance switching, including user choice saved through `ExtensionContext.globalState` across sessions.
- Adds immediate webview-state caching to reduce theme flicker when refreshing a view. System follows OS `prefers-color-scheme` dynamically.
- Styles the AI workspace, lessons, progress, roadmap, and Markdown answers for both dark and light themes, keeping code blocks high contrast.
- Preserves AI modes, Live/Reliable, streaming fallback, Fast Reliable preset, answer depth, Markdown + Copy, question map, lessons, SQLite progress, and privacy behavior.
- No new npm or Python dependencies, network fonts, telemetry, cloud APIs, or 3D libraries.

## Files changed
- `webview/src/main.tsx` (brand header, dashboard, selector, new icons)
- `webview/src/style.css` (unchanged base, repackaged to confirm baseline)
- `src/extension/panel.ts` (load and save VS Code theme preference)
- `media/sensei.svg` (themed extension activity icon)

## Files added
- `webview/src/brand-theme.css` (dark, light and OS-mode palettes plus CSS visuals)
- `webview/src/themePreference.ts` (safe theme validation)
- `webview/src/themePreference.test.ts` (three new regression tests)
- `webview/src/assets/syntax-sensei-ss.png` (SS logo image, generated specifically for Syntax-Sensei)

## Installation
See `README_INSTALL.md` in the patch ZIP. The installer checks SHA-256 of the provided Fix 09 main.tsx, Fix 08 style.css and Fix 06 panel.ts before replacing anything; CRLF vs LF is normalized.
Existing user changes cause it to stop rather than overwrite them. The backup folder and rollback procedure are recorded.

## Accessibility / performance
All core actions remain buttons. Selected theme is conveyed via `aria-pressed`, navigation via `aria-current`. Focus rings, contrast and responsive layouts are included. Logo glow and card transitions are CSS-only and respect reduced-motion preferences. No WebGL, 3D engine, additional runtime dependencies, or external requests.

## Testing
1. Run `npm run check:webview` then `powershell -ExecutionPolicy Bypass -File .\scripts\test-phase2.ps1`.
2. Expected React/Vitest count is 14 (previous 11 + three theme tests) and Python count is 32 based on confirmed Fix 09 results. Test counts can change if you modified the project.
3. Run `npm run build`, `npm audit` and `npx --no-install vsce ls`.
4. Open Extension Development Host (F5); test Dark, Light and System. Change Windows color mode, verify System updates, and verify choice after closing/reopening VS Code.
5. Test both dashboard and sidebar versions; AI Live/Reliable, question map, formatted code, lessons and progress.
6. Check dashboard/AI at narrow window widths (sidebar should scroll horizontally on mobile).
7. Review `git status` before staging; don't commit until satisfied.

## Known limitations
- System mode follows the operating-system color scheme, not necessarily the VS Code editor theme if different.
- Image assets and icons are decorative; no new backend intelligence or performance improvements are claimed.
- Chrome `file://dist/webview/index.html` is not a supported method for testing the actual extension webview.
