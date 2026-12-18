import {describe,expect,it} from 'vitest';
import * as React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import JavaCourse,{javaChapterIdValid,javaMasteredChapter,selectionText} from './JavaCourse';
import CourseAcademy,{TrackIcon} from './CourseAcademy';

describe('Phase 3.7 complete Java course',()=>{
  it('accepts only the eighteen stable Java chapter identifiers',()=>{
    expect(javaChapterIdValid('java-01')).toBe(true);
    expect(javaChapterIdValid('java-18')).toBe(true);
    for(const id of ['c-00','java-19','c-1','python-01','../../../secret']) expect(javaChapterIdValid(id)).toBe(false);
  });
  it('never awards mastery based on a studied marker alone',()=>{
    expect(javaMasteredChapter(true,false)).toBe(false);
    expect(javaMasteredChapter(false,true)).toBe(false);
    expect(javaMasteredChapter(true,true)).toBe(true);
  });
  it('bounds selected text and preserves Java symbols',()=>{
    expect(selectionText('  int *p  ')).toBe('int *p');
    expect(selectionText('x'.repeat(140)).length).toBe(80);
  });
  it('renders offline Java course and clearly requires capstone review without VS Code',()=>{
    const html=renderToStaticMarkup(React.createElement(JavaCourse,{bridge:undefined,onBack:()=>{},onOpenAssessment:()=>{}}));
    expect(html).toContain('PHASE 03.7');
    expect(html).toContain('Java chapter library');
    expect(html).toContain('capstone is independently reviewed');
    expect(html).toContain('Review required');
    expect(html).not.toContain('Course completed');
  });
  it('keeps both Python and Java catalog navigation available',()=>{
    const html=renderToStaticMarkup(React.createElement(CourseAcademy,{bridge:undefined}));
    expect(html).toContain('Complete Python (18) + C (17) + C++ (18) + Java (18)');
    expect(html).toContain('Phase 3.7');
    expect(renderToStaticMarkup(React.createElement(TrackIcon,{id:'c'}))).toContain('C programming hexagon');
  });
});
