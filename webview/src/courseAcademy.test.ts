import { describe, expect, it } from 'vitest';
import * as React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import CourseAcademy, { TrackIcon, courseCatalogIsValid, introductoryLessonLabel } from './CourseAcademy';

describe('Phase 3.1 course academy', () => {
  it('validates unique twelve-track catalogs rather than arbitrary responses', () => {
    const courses = Array.from({ length: 12 }, (_, index) => ({id: `track${index}`}));
    expect(courseCatalogIsValid({courses: courses as any})).toBe(true);
    expect(courseCatalogIsValid({courses: courses.slice(1) as any})).toBe(false);
    expect(courseCatalogIsValid({courses: Array(12).fill({id:'same'}) as any})).toBe(false);
    expect(courseCatalogIsValid(undefined)).toBe(false);
  });
  it('provides accessible offline course iconography', () => {
    for (const id of ['python','java','c','cpp','r','javascript','html','css','sql','excel','powerbi','statistics']) {
      const html=renderToStaticMarkup(React.createElement(TrackIcon, {id}));
      expect(html).toContain('<svg');
      expect(html).toContain('aria-label=');
      expect(html).not.toContain('http://');
    }
  });
  it('uses an accurate introduction label rather than a confusing sample-course action', () => {
    expect(introductoryLessonLabel(false)).toBe('Open introductory lesson ↗');
    expect(introductoryLessonLabel(true)).toBe('✓ Open introductory lesson ↗');
  });
  it('shows honest preview scope when rendered outside VS Code', () => {
    const html=renderToStaticMarkup(React.createElement(CourseAcademy, {bridge:undefined}));
    expect(html).toContain('Phase 3.8');
    expect(html).toContain('C++ (18)');
    expect(html).toContain('Complete Python');
    expect(html).toContain('C (17)');
    expect(html).toContain('Java (18)');
    expect(html).toContain('R (17)');
    expect(html).toContain('later approved milestones');
  });
});
