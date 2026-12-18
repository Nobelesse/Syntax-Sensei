import {describe,expect,it} from 'vitest';
import * as React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import CppCourse,{cppChapterIdValid,cppMasteredChapter,selectionText} from './CppCourse';
import CourseAcademy,{TrackIcon} from './CourseAcademy';

describe('Phase 3.6 complete C++ course',()=>{
  it('accepts only the eighteen stable C++ chapter identifiers',()=>{
    expect(cppChapterIdValid('cpp-01')).toBe(true);
    expect(cppChapterIdValid('cpp-18')).toBe(true);
    for(const id of ['c-00','cpp-19','c-1','python-01','../../../secret']) expect(cppChapterIdValid(id)).toBe(false);
  });
  it('never awards mastery based on a studied marker alone',()=>{
    expect(cppMasteredChapter(true,false)).toBe(false);
    expect(cppMasteredChapter(false,true)).toBe(false);
    expect(cppMasteredChapter(true,true)).toBe(true);
  });
  it('bounds selected text and preserves C++ symbols',()=>{
    expect(selectionText('  int *p  ')).toBe('int *p');
    expect(selectionText('x'.repeat(140)).length).toBe(80);
  });
  it('renders offline C++ course and clearly requires capstone review without VS Code',()=>{
    const html=renderToStaticMarkup(React.createElement(CppCourse,{bridge:undefined,onBack:()=>{},onOpenAssessment:()=>{}}));
    expect(html).toContain('PHASE 03.6');
    expect(html).toContain('C++ chapter library');
    expect(html).toContain('capstone is independently reviewed');
    expect(html).toContain('Review required');
    expect(html).not.toContain('Course completed');
  });
  it('keeps both Python and C++ catalog navigation available',()=>{
    const html=renderToStaticMarkup(React.createElement(CourseAcademy,{bridge:undefined}));
    expect(html).toContain('Complete Python (18) + C (17) + C++ (18)');
    expect(html).toContain('Phase 3.6');
    expect(renderToStaticMarkup(React.createElement(TrackIcon,{id:'c'}))).toContain('C programming hexagon');
  });
});
