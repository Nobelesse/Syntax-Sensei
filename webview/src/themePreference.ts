/** Explicit UI theme selection. "system" uses the operating-system appearance. */
export type ThemePreference = 'dark' | 'light' | 'system';

export function normalizeTheme(value: unknown): ThemePreference {
  return value === 'dark' || value === 'light' || value === 'system' ? value : 'system';
}

export function resolveTheme(preference: ThemePreference, systemPrefersDark: boolean): 'dark' | 'light' {
  return preference === 'system' ? (systemPrefersDark ? 'dark' : 'light') : preference;
}
