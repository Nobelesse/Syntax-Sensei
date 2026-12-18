import { describe, expect, it } from 'vitest';
import * as React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import LearningProgress, { LearningOverview } from './LearningProgressView';
import { safePercent, validLearningSummary, type LearningSummary } from './learningProgress';
import { resetLearningScroll } from './learningScroll';
const summary: LearningSummary = {
  chapters_studied:4,chapters_available:100,chapters_mastered:2,study_percent:6,
  intro_lessons_studied:1,intro_lessons_available:10,legacy_python_completed:1,legacy_python_total:3,
  submitted_attempts:8,assessments_passed:4,weak_topic_count:2,
  tracks:[
    {id:'python',name:'Python',status:'full_course',available:18,studied:3,mastered:2,planned_chapters:18},
    {id:'c',name:'C',status:'full_course',available:17,studied:0,mastered:0,planned_chapters:17},
    {id:'cpp',name:'C++',status:'full_course',available:18,studied:0,mastered:0,planned_chapters:18},
    {id:'java',name:'Java',status:'full_course',available:18,studied:0,mastered:0,planned_chapters:18},
    {id:'r',name:'R',status:'full_course',available:17,studied:0,mastered:0,planned_chapters:17},
    {id:'logic',name:'Programming Logic',status:'full_course',available:12,studied:1,mastered:0,planned_chapters:12},
    ...['javascript','html','css','sql','excel','powerbi','statistics'].map(id => ({id,name:id,status:'introductory_preview' as const,available:1,studied:id==='javascript'?1:0,mastered:0,planned_chapters:18}))
  ],
  last_visited:{course_id:'python',item_id:'python-07',kind:'chapter',title:'Functions',visited_at:'2026-12-17T11:00:00Z'},
  recent_visits:[{course_id:'python',item_id:'python-07',kind:'chapter',title:'Functions',visited_at:'2026-12-17T11:00:00Z'}],
  course_completion_awarded:false,progress_basis:'published_python_c_cpp_java_r_and_logic_chapters_only',
};
describe('Phase 3.4 live learner progress',()=>{
  it('uses real published full chapter counts and avoids the three-lesson dashboard',()=>{
    const html=renderToStaticMarkup(React.createElement(LearningOverview,{summary,onOpenLearning:()=>{},onOpenProgress:()=>{}}));
    expect(html).toContain('4');
    expect(html).toContain('100');
    expect(html).toContain('Functions');
    expect(html).not.toContain('LESSONS COMPLETED');
  });
  it('distinguishes introductory previews and previous Python fundamentals',()=>{
    const html=renderToStaticMarkup(React.createElement(LearningProgress,{summary,onOpenLearning:()=>{},onOpenLegacy:()=>{},onRefresh:()=>{}}));
    expect(html).toContain('Introduction only'); // intro preview legend
    expect(html).toContain('original introductory lessons completed');
    expect(html).toContain('Functions');
    expect(html).toContain('not</b> a completion certificate');
  });
  it('bounds percentages and validates summary inventory',()=>{
    expect(safePercent(4,30)).toBe(13);
    expect(safePercent(1,0)).toBe(0);
    expect(safePercent(100,2)).toBe(100);
    expect(safePercent(-2,30)).toBe(0);
    expect(validLearningSummary(summary)).toBe(true);
    expect(validLearningSummary({...summary,tracks:[]})).toBe(false);
  });
  it('scroll helper is safe outside document environments',()=>{
    expect(()=>resetLearningScroll()).not.toThrow();
  });
});
