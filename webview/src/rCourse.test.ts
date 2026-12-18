import {describe,expect,it} from 'vitest';
import * as React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import RCourse,{rChapterIdValid,rMasteredChapter,selectionText} from './RCourse';
import CourseAcademy,{TrackIcon} from './CourseAcademy';

describe('Phase 3.8 complete R course',()=>{
  it('accepts only the seventeen stable R chapter identifiers',()=>{
    expect(rChapterIdValid('r-01')).toBe(true);
    expect(rChapterIdValid('r-17')).toBe(true);
    for(const id of ['r-00','r-18','r-1','python-01','../../../secret']) expect(rChapterIdValid(id)).toBe(false);
  });
  it('never awards mastery based on a studied marker alone',()=>{
    expect(rMasteredChapter(true,false)).toBe(false);
    expect(rMasteredChapter(false,true)).toBe(false);
    expect(rMasteredChapter(true,true)).toBe(true);
  });
  it('bounds selected text and preserves R symbols',()=>{
    expect(selectionText('  <-  ')).toBe('<-');
    expect(selectionText('x'.repeat(140)).length).toBe(80);
  });
  it('renders offline R course and clearly requires capstone review without VS Code',()=>{
    const html=renderToStaticMarkup(React.createElement(RCourse,{bridge:undefined,onBack:()=>{},onOpenAssessment:()=>{}}));
    expect(html).toContain('PHASE 03.8');
    expect(html).toContain('R chapter library');
    expect(html).toContain('capstone is independently reviewed');
    expect(html).toContain('Review required');
    expect(html).not.toContain('Course completed');
  });
  it('keeps both Python and R catalog navigation available',()=>{
    const html=renderToStaticMarkup(React.createElement(CourseAcademy,{bridge:undefined}));
    expect(html).toContain('Complete Python (18) + C (17) + C++ (18) + Java (18) + R (17)');
    expect(html).toContain('Phase 3.8');
    expect(renderToStaticMarkup(React.createElement(TrackIcon,{id:'c'}))).toContain('C programming hexagon');
  });
});
