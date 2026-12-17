import { describe, expect, it } from 'vitest';
import * as React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { Flowchart, validLogicIndex, type LogicIndex } from './LogicFoundation';

const index: LogicIndex={
  id:'logic',title:'Programming Logic Foundation',description:'Reviewed offline content',completion_policy:'studied only',no_ollama_required:true,
  chapters:Array.from({length:12},(_,i)=>({id:`logic-${String(i+1).padStart(2,'0')}`,sequence:i+1,title:`Chapter ${i+1}`,focus:'Learn',status:'available',sections:4,examples:2,exercises:3,concepts:6}))
};

describe('Phase 3.2 logic foundation UI',()=>{
  it('accepts the complete ordered 12-chapter index',()=>{
    expect(validLogicIndex(index)).toBe(true);
  });
  it('rejects missing, duplicated and non-reviewed chapters',()=>{
    expect(validLogicIndex({...index,chapters:index.chapters.slice(1)})).toBe(false);
    expect(validLogicIndex({...index,chapters:[...index.chapters.slice(0,11),index.chapters[0]]})).toBe(false);
    expect(validLogicIndex({...index,chapters:index.chapters.map((c,i)=>i===5?{...c,status:'planned'}:c)})).toBe(false);
    expect(validLogicIndex(undefined)).toBe(false);
  });
  it('renders accessible SVG flowchart and its readable text alternative',()=>{
    const html=renderToStaticMarkup(React.createElement(Flowchart,{
      flow:{title:'Threshold',text_alternative:'If score reaches 50, pass; otherwise retry.',nodes:[{id:'start',x:360,y:30,type:'terminator',label:'Start'},{id:'decision',x:360,y:220,type:'decision',label:'Score >= 50?'},{id:'yes',x:150,y:330,type:'process',label:'Pass'},{id:'no',x:570,y:330,type:'process',label:'Retry'}],edges:[{source:'start',target:'decision',label:''},{source:'decision',target:'yes',label:'YES'},{source:'decision',target:'no',label:'NO'}]}
    }));
    expect(html).toContain('role="img"');
    expect(html).toContain('If score reaches 50, pass');
    expect(html).toContain('YES');
    expect(html).toContain('NO');
    expect(html).toContain('polygon');
  });
});
