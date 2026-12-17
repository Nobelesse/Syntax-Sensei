import { describe, expect, it } from 'vitest';
import { answeredCount, formatAnswer, percent, type AssessmentQuestion } from './AssessmentCenter';
const questions:AssessmentQuestion[]=[
  {id:'one',type:'single_choice',prompt:'First?',topic:'one',points:1,choices:[{id:'opt-0',text:'A'}]},
  {id:'two',type:'multiple_choice',prompt:'Second?',topic:'two',points:1,choices:[{id:'opt-1',text:'B'}]},
  {id:'three',type:'predict_output',prompt:'Third?',topic:'three',points:1},
];
describe('Phase 3.3 assessment UI helpers',()=>{
  it('counts answered responses, not blank strings or empty lists',()=>{
    expect(answeredCount(questions,{one:'opt-0',two:[],three:' '})).toBe(1);
    expect(answeredCount(questions,{one:'opt-0',two:['opt-1'],three:'hello'})).toBe(3);
  });
  it('formats multiple response choice labels',()=>{
    expect(formatAnswer(['opt-1'],[{id:'opt-1',text:'B'}])).toBe('B');
    expect(formatAnswer('opt-0',[{id:'opt-0',text:'A'}])).toBe('A');
    expect(formatAnswer(null)).toBe('Not answered');
  });
  it('calculates percentages without division by zero',()=>{
    expect(percent(7,10)).toBe(70);expect(percent(0,0)).toBe(0);expect(percent(2,3)).toBe(67);
  });
});
