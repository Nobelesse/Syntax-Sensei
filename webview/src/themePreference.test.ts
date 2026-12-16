import { describe, expect, it } from 'vitest';
import { normalizeTheme, resolveTheme } from './themePreference';

describe('theme persistence values', () => {
  it('accepts the three supported theme modes', () => {
    expect(normalizeTheme('dark')).toBe('dark');
    expect(normalizeTheme('light')).toBe('light');
    expect(normalizeTheme('system')).toBe('system');
  });
  it('rejects untrusted theme values', () => {
    expect(normalizeTheme('sepia')).toBe('system');
    expect(normalizeTheme(null)).toBe('system');
    expect(normalizeTheme({theme: 'dark'})).toBe('system');
  });
  it('uses OS preference only in system mode', () => {
    expect(resolveTheme('system', true)).toBe('dark');
    expect(resolveTheme('system', false)).toBe('light');
    expect(resolveTheme('dark', false)).toBe('dark');
    expect(resolveTheme('light', true)).toBe('light');
  });
});
