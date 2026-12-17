/** Reset the reading viewport on page/assessment navigation, not on typing an answer. */
export function resetLearningScroll(): void {
  if (typeof document === 'undefined') return;
  const root = document.scrollingElement;
  if (root) root.scrollTop = 0;
  document.documentElement.scrollTop = 0;
  if (document.body) document.body.scrollTop = 0;
  // VS Code Chromium uses the document viewport for the wide Course Academy.
  if (typeof window !== 'undefined' && typeof window.scrollTo === 'function') {
    try { window.scrollTo(0, 0); } catch { /* headless test renderers may not implement scrolling */ }
  }
}
