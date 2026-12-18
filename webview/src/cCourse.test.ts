import {describe,expect,it} from 'vitest';
import * as React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import CCourse,{cChapterIdValid,cMasteredChapter,selectionText} from './CCourse';
import CourseAcademy,{TrackIcon} from './CourseAcademy';

describe('Phase 3.5 complete C course',()=>{
  it('accepts only the seventeen stable C chapter identifiers',()=>{
    expect(cChapterIdValid('c-01')).toBe(true);
    expect(cChapterIdValid('c-17')).toBe(true);
    for(const id of ['c-00','c-18','c-1','python-01','../../../secret']) expect(cChapterIdValid(id)).toBe(false);
  });
  it('never awards mastery based on a studied marker alone',()=>{
    expect(cMasteredChapter(true,false)).toBe(false);
    expect(cMasteredChapter(false,true)).toBe(false);
    expect(cMasteredChapter(true,true)).toBe(true);
  });
  it('bounds selected text and preserves C symbols',()=>{
    expect(selectionText('  int *p  ')).toBe('int *p');
    expect(selectionText('x'.repeat(140)).length).toBe(80);
  });
  it('renders offline C course and clearly requires capstone review without VS Code',()=>{
    const html=renderToStaticMarkup(React.createElement(CCourse,{bridge:undefined,onBack:()=>{},onOpenAssessment:()=>{}}));
    expect(html).toContain('PHASE 03.5');
    expect(html).toContain('C chapter library');
    expect(html).toContain('capstone is independently reviewed');
    expect(html).toContain('Review required');
    expect(html).not.toContain('Course completed');
  });
  it('keeps both Python and C catalog navigation available',()=>{
    const html=renderToStaticMarkup(React.createElement(CourseAcademy,{bridge:undefined}));
    expect(html).toContain('Complete Python (18) + C (17)');
    expect(html).toContain('Phase 3.6');
    expect(html).toContain('C++ (18)');
    expect(renderToStaticMarkup(React.createElement(TrackIcon,{id:'c'}))).toContain('C programming hexagon');
  });
});
