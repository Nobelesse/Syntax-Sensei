import { describe, expect, it } from 'vitest';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import PythonCourse,{pythonChapterIdValid,pythonMasteredChapter,selectionText} from './PythonCourse';

describe('Phase 3.4 complete Python course',()=>{
  it('accepts only the eighteen stable chapter IDs',()=>{
    expect(pythonChapterIdValid('python-01')).toBe(true);
    expect(pythonChapterIdValid('python-18')).toBe(true);
    expect(pythonChapterIdValid('python-intro')).toBe(false);
    expect(pythonChapterIdValid('python-19')).toBe(false);
    expect(pythonChapterIdValid('../../secrets')).toBe(false);
  });
  it('does not label a studied but unpassed chapter as mastered',()=>{
    expect(pythonMasteredChapter(true,false)).toBe(false);
    expect(pythonMasteredChapter(false,true)).toBe(false);
    expect(pythonMasteredChapter(true,true)).toBe(true);
  });
  it('bounds learner text selections',()=>{
    expect(selectionText('  +=  ')).toBe('+=');
    expect(selectionText('x'.repeat(100)).length).toBe(80);
  });
  it('renders an honest capstone review requirement outside VS Code',()=>{
    const html=renderToStaticMarkup(React.createElement(PythonCourse,{bridge:undefined,onBack:()=>{},onOpenAssessment:()=>{}}));
    expect(html).toContain('capstone is independently reviewed');
    expect(html).toContain('Python chapter library');
    expect(html).not.toContain('Course completed');
  });
});
