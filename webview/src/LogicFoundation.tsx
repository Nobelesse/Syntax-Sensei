import * as React from 'react';
import { resetLearningScroll } from './learningScroll';
import { useEffect, useRef, useState } from 'react';
import type { AcademyBridge } from './CourseAcademy';
import './logic-foundation.css';

export interface LogicChapterSummary { id:string; sequence:number; title:string; focus:string; status:string; sections:number; examples:number; exercises:number; concepts:number }
export interface LogicIndex { id:string; title:string; description:string; chapters:LogicChapterSummary[]; completion_policy:string; no_ollama_required:boolean }
export interface LogicConcept { id:string; term:string; name:string; meaning:string; example:string; common_mistake:string; context:string }
interface Section { heading:string; body:string }
interface WorkedExample { id:string; title:string; input:string; pseudocode:string; expected_output:string; walkthrough:string[]; notes:string }
interface Exercise { id:string; difficulty:string; title:string; task:string; hint:string; reference_solution:string; review_criterion:string }
interface Question { question:string; answer:string }
interface Node { id:string; x:number; y:number; type:'terminator'|'io'|'decision'|'process'; label:string }
interface Edge { source:string; target:string; label:string; route?:'loop' }
interface Flow { title:string; nodes:Node[]; edges:Edge[]; text_alternative:string }
export interface LogicChapter { id:string; sequence:number; title:string; focus:string; objectives:string[]; sections:Section[]; examples:WorkedExample[]; exercises:Exercise[]; knowledge_checks:Question[]; concepts:LogicConcept[]; flowchart:Flow; completion_rule:string }

export function validLogicIndex(index:LogicIndex|undefined):boolean {
  return Boolean(index && index.id==='logic' && Array.isArray(index.chapters) && index.chapters.length===12 &&
    index.chapters.every((c,i)=>c.id===`logic-${String(i+1).padStart(2,'0')}` && c.status==='available'));
}

function words(label:string,max=23):string[] {
  const result:string[]=[]; let line='';
  for(const word of label.split(/\s+/)) {
    if(line && (line+' '+word).length>max) {result.push(line);line=word;}
    else line=line?line+' '+word:word;
  }
  if(line)result.push(line);
  return result.slice(0,4);
}

export function Flowchart({flow}:{flow:Flow}) {
  const lookup=new Map(flow.nodes.map(n=>[n.id,n]));
  const point=(node:Node,target:Node) => {
    const dx=target.x-node.x,dy=target.y-node.y;
    const length=Math.hypot(dx,dy)||1;
    const radiusX=node.type==='decision'?96:node.type==='io'?96:91;
    const radiusY=node.type==='decision'?40:29;
    // Safely stop each connector at the shape's approximate boundary.
    const scalar=Math.min(radiusX/Math.max(Math.abs(dx/length),0.001),radiusY/Math.max(Math.abs(dy/length),0.001));
    return {x:node.x+dx/length*scalar,y:node.y+dy/length*scalar};
  };
  return <figure className="logic-flow-figure">
    <figcaption>{flow.title}</figcaption>
    <svg viewBox="0 0 720 492" role="img" aria-label={flow.text_alternative}>
      <defs><marker id="logic-flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M 0 0 L 8 4 L 0 8 z" fill="var(--ss-accent)"/></marker></defs>
      {flow.edges.map((edge,i)=>{
        const a=lookup.get(edge.source),b=lookup.get(edge.target);if(!a||!b)return null;
        const p=point(a,b),q=point(b,a);
        const d=edge.route==='loop' ? (a.x<360?'M56 334 L35 334 L35 185 L258 185 L258 231':'M664 334 L690 334 L690 185 L462 185 L462 231') : `M${p.x},${p.y} L${q.x},${q.y}`;
        return <g key={`${i}-${edge.source}`}><path d={d} className="logic-flow-edge" markerEnd="url(#logic-flow-arrow)"/>
          {edge.label && <text x={edge.route==='loop'?(a.x<360?70:625):(p.x+q.x)/2+(edge.label==='YES'?-10:10)} y={edge.route==='loop'?176:(p.y+q.y)/2-7} className="logic-flow-edge-label">{edge.label}</text>}</g>;
      })}
      {flow.nodes.map(n=>{
        const lines=words(n.label,n.type==='decision'?21:24);
        return <g key={n.id}>
          {n.type==='decision'?<polygon points={`${n.x},${n.y-42} ${n.x+102},${n.y} ${n.x},${n.y+42} ${n.x-102},${n.y}`} className="logic-flow-shape logic-flow-decision"/>:
            n.type==='io'?<polygon points={`${n.x-78},${n.y-30} ${n.x+103},${n.y-30} ${n.x+78},${n.y+30} ${n.x-103},${n.y+30}`} className="logic-flow-shape"/>:
              <rect x={n.x-94} y={n.y-29} width="188" height="58" rx={n.type==='terminator'?29:8} className="logic-flow-shape"/>}
          <text x={n.x} y={n.y-(lines.length-1)*8} textAnchor="middle" className="logic-flow-text">
            {lines.map((line,i)=><tspan key={i} x={n.x} dy={i===0?0:16}>{line}</tspan>)}
          </text>
        </g>;
      })}
    </svg>
    <p className="logic-assistive">Diagram explanation: {flow.text_alternative}</p>
  </figure>;
}

function ReviewedChapter({chapter,studied,loading,bridge,onStudy,onAssess,onExplain,onSelect,selectedText,concept,conceptNotice}:{
  chapter:LogicChapter;studied:boolean;loading:boolean;bridge:AcademyBridge;onStudy:()=>void;onAssess:(assessmentId:string)=>void;onExplain:(term:string)=>void;
  onSelect:(selected:string)=>void;selectedText:string;concept:LogicConcept|null;conceptNotice:string;
}) {
  const [reveal,setReveal]=useState<string[]>([]);
  useEffect(()=>setReveal([]),[chapter.id]);
  const toggle=(key:string)=>setReveal(items=>items.includes(key)?items.filter(x=>x!==key):[...items,key]);
  function captureSelection() {
    const selection=window.getSelection()?.toString().trim().slice(0,80)??'';
    if(selection)onSelect(selection);
  }
  return <article className="logic-lesson" onMouseUp={captureSelection}>
    <div className="academy-label">REVIEWED OFFLINE CONTENT · CHAPTER {chapter.sequence} OF 12</div>
    <h2>{chapter.title}</h2><p className="logic-focus">{chapter.focus}</p>
    <section><h3>What you will learn</h3><ul>{chapter.objectives.map(o=><li key={o}>{o}</li>)}</ul></section>
    <section><h3>Concepts and detailed explanations</h3>{chapter.sections.map((s,i)=><div key={i} className="logic-section"><h4>{String(i+1).padStart(2,'0')} · {s.heading}</h4><p>{s.body}</p></div>)}</section>
    <section><h3>Flowchart · learn the control path</h3><Flowchart flow={chapter.flowchart}/><p className="logic-assistive">Ovals start and end the process, parallelograms show input/output, diamonds split decisions, and arrows show the next operation.</p></section>
    <section><h3>Worked examples and verified results</h3><p className="logic-assistive">These pseudocode cases have separate deterministic reference tests. Pseudocode is not directly executable source code.</p>
      {chapter.examples.map((ex,i)=><div className="logic-example" key={ex.id}><h4>Example {i+1}: {ex.title}</h4><p><strong>Input:</strong> {ex.input}</p><pre><code>{ex.pseudocode}</code></pre>
        <div className="academy-output"><strong>EXPECTED RESULT</strong><p>{ex.expected_output}</p></div>
        <h5>Trace it step by step</h5><ol>{ex.walkthrough.map((s,j)=><li key={j}>{s}</li>)}</ol><p className="logic-assistive">{ex.notes}</p>
      </div>)}
    </section>
    <section><h3>Explain This · symbols and terms</h3><p className="logic-assistive">Select a reviewed term to see its name, exact meaning, example and common mistake. Or highlight a matching term above. Definitions are specific to this chapter.</p>
      <div className="logic-concept-buttons">{chapter.concepts.map(c=><button type="button" key={c.id} onClick={()=>onExplain(c.term)} title={`Explain ${c.name}`}>{c.term}</button>)}</div>
      {selectedText&&<div className="academy-selection"><span>Selected: <b>{selectedText}</b></span><button type="button" onClick={()=>onExplain(selectedText)}>Explain selection</button><button type="button" onClick={()=>onSelect('')}>Clear</button></div>}
      {conceptNotice&&<div role="status" className="logic-notice">{conceptNotice}</div>}
      {concept&&<div className="academy-definition" role="region" aria-label="Reviewed concept explanation"><div className="academy-label">REVIEWED OFFLINE DEFINITION</div><h4>{concept.term} — {concept.name}</h4><p>{concept.meaning}</p><strong>Example</strong><p>{concept.example}</p><strong>Common mistake</strong><p>{concept.common_mistake}</p></div>}
    </section>
    <section><h3>Practice · three increasing challenges</h3><p className="logic-assistive">Work through each problem yourself, then reveal the hint or reference answer. Practice is not auto-graded in Phase 3.2.</p>
      {chapter.exercises.map(ex=><div className="logic-exercise" key={ex.id}><div className="logic-exercise-title"><h4>{ex.title}</h4><span>{ex.difficulty}</span></div><p>{ex.task}</p>
        <div className="logic-actions"><button type="button" onClick={()=>toggle(`${ex.id}-hint`)} aria-expanded={reveal.includes(`${ex.id}-hint`)}>{reveal.includes(`${ex.id}-hint`)?'Hide hint':'Show hint'}</button><button type="button" onClick={()=>toggle(`${ex.id}-solution`)} aria-expanded={reveal.includes(`${ex.id}-solution`)}>{reveal.includes(`${ex.id}-solution`)?'Hide reference answer':'Reveal reference answer'}</button></div>
        {reveal.includes(`${ex.id}-hint`)&&<p className="logic-revealed"><b>Hint:</b> {ex.hint}</p>}
        {reveal.includes(`${ex.id}-solution`)&&<div className="logic-revealed"><b>Reference response:</b> <p>{ex.reference_solution}</p><b>Review criterion:</b> <p>{ex.review_criterion}</p></div>}
      </div>)}
    </section>
    <section><h3>Check your understanding</h3>{chapter.knowledge_checks.map((q,i)=><div key={i} className="logic-knowledge"><p><b>Q{i+1}.</b> {q.question}</p><button type="button" onClick={()=>toggle(`answer-${i}`)} aria-expanded={reveal.includes(`answer-${i}`)}>{reveal.includes(`answer-${i}`)?'Hide explanation':'Show explanation'}</button>{reveal.includes(`answer-${i}`)&&<p className="logic-revealed">{q.answer}</p>}</div>)}</section>
    <section className="logic-finish"><h3>Offline assessment · Phase 3.3</h3>
      <p>Take a 5-question knowledge check or a 15-question chapter test. You can retake either test; chapter mastery requires a passing test and the chapter marked studied.</p>
      <div className="logic-actions"><button type="button" onClick={()=>onAssess(`${chapter.id}-quiz`)}>Take lesson quiz ↗</button><button type="button" onClick={()=>onAssess(`${chapter.id}-test`)}>Take chapter test ↗</button></div>
      <h3>Chapter review</h3><p>{chapter.completion_rule}</p><button disabled={loading||!bridge} className="academy-complete" onClick={onStudy}>{studied?'✓ Studied — undo marker':'Mark chapter studied'}</button></section>
  </article>;
}

export default function LogicFoundation({bridge,onBack,onOpenAssessment,initialChapterId}:{bridge:AcademyBridge;onBack:()=>void;onOpenAssessment:(assessmentId:string)=>void;initialChapterId?:string|null}) {
  const [index,setIndex]=useState<LogicIndex|null>(null);
  const [chapterId,setChapterId]=useState<string|null>(null);
  const [chapter,setChapter]=useState<LogicChapter|null>(null);
  const [studiedIds,setStudiedIds]=useState<string[]>([]);
  const [concept,setConcept]=useState<LogicConcept|null>(null);
  const [selectedText,setSelectedText]=useState('');
  const [conceptNotice,setConceptNotice]=useState('');
  const [error,setError]=useState('');
  const [loading,setLoading]=useState('Loading programming logic…');
  const chapterRef=useRef<string|null>(null);

  useEffect(()=>{
    const onMessage=(event:MessageEvent)=>{
      const m=event.data;if(!m||typeof m!=='object')return;
      if(m.type==='logicIndex') {
        if(!validLogicIndex(m.data?.course)){setError('Logic foundation content is incomplete. Check the backend.');setLoading('');return;}
        setIndex(m.data.course);setStudiedIds(m.data.studied_ids);setLoading('');
      } else if(m.type==='logicChapter') {
        if(m.data?.chapter?.id!==chapterRef.current)return;
        setChapter(m.data.chapter);setLoading('');
      } else if(m.type==='logicProgress') {
        setStudiedIds(m.data.studied_ids);setLoading('');
      } else if(m.type==='logicConcept') {
        if(m.data?.concept?.context!==chapterRef.current)return;
        setConcept(m.data.concept);setConceptNotice('');setLoading('');
      } else if(m.type==='logicError') {
        if(m.operation==='getLogicConcept')setConceptNotice('No reviewed definition for this exact selection in this chapter. Try one of the glossary buttons.');
        else setError(typeof m.message==='string'?m.message:'The offline logic course could not load.');
        setLoading('');
      }
    };
    window.addEventListener('message',onMessage);
    bridge?.postMessage({type:'getLogicIndex'});
    if(initialChapterId && /^logic-(0[1-9]|1[0-2])$/.test(initialChapterId)) {
      chapterRef.current=initialChapterId;setChapterId(initialChapterId);
      bridge?.postMessage({type:'getLogicChapter',logicChapterId:initialChapterId});
      bridge?.postMessage({type:'recordLearningVisit',courseId:'logic',itemId:initialChapterId,visitKind:'chapter'});
    }
    return ()=>window.removeEventListener('message',onMessage);
  },[bridge]);

  function openChapter(id:string) {
    bridge?.postMessage({type:'recordLearningVisit',courseId:'logic',itemId:id,visitKind:'chapter'});
    chapterRef.current=id;setChapterId(id);setChapter(null);setConcept(null);setConceptNotice('');setSelectedText('');setError('');setLoading('Loading reviewed chapter…');
    bridge?.postMessage({type:'getLogicChapter',logicChapterId:id});
  }
  function explain(term:string) {
    if(!chapterId||!term.trim())return;
    setConcept(null);setConceptNotice('');setLoading('Finding reviewed definition…');
    bridge?.postMessage({type:'getLogicConcept',logicChapterId:chapterId,term:term.trim()});
  }
  React.useLayoutEffect(() => { resetLearningScroll(); }, [chapterId]);
  return <section className="academy logic-foundation" aria-label="Programming Logic Foundation">
    <button className="academy-back" type="button" onClick={onBack}>← Course Academy</button>
    <div className="academy-eyebrow">// PHASE 03 · MILESTONE 3.3</div>
    <h1>Programming <span>Logic Foundation.</span></h1>
    <p className="academy-lead">A complete offline-first foundation across 12 reviewed chapters: detailed explanations, 24 verified pseudocode examples, 12 accessible flowcharts, 36 guided exercises and 72 context-specific glossary entries.</p>
    <div className="academy-notice"><strong>Learning status:</strong> Chapters can be marked <em>studied</em>. Chapter tests and final assessments now use reviewed offline content, deterministic scoring and saved attempts. Chapter mastery requires a passing test AND studied marker. No Ollama connection is needed.</div>
    <div className="logic-actions"><button type="button" onClick={()=>onOpenAssessment('logic-final')}>Take Programming Logic Final Exam ↗</button></div>
    {error&&<div className="academy-error" role="alert">{error}<button type="button" onClick={()=>{setError('');setLoading('Loading…');bridge?.postMessage(chapterId?{type:'getLogicChapter',logicChapterId:chapterId}:{type:'getLogicIndex'});}}>Retry</button></div>}
    {loading&&<div className="academy-loading" role="status">{loading}</div>}
    {!bridge&&<p className="academy-error">Open this Academy through the VS Code extension.</p>}
    {index&&<div className="academy-course-layout logic-layout"><nav className="academy-chapters" aria-label="Logic chapter navigation">
      <h3>12 reviewed chapters</h3><p>{studiedIds.length}/12 marked studied · progress saved locally</p>
      {index.chapters.map(ch=><button type="button" key={ch.id} className={`logic-chapter-button ${chapterId===ch.id?'logic-chapter-active':''}`} onClick={()=>openChapter(ch.id)} aria-current={chapterId===ch.id?'page':undefined}>
        <span><b>{String(ch.sequence).padStart(2,'0')}</b> {ch.title}</span><small>{studiedIds.includes(ch.id)?'✓ Studied':'Not yet studied'} · {ch.examples} examples · {ch.exercises} exercises</small>
      </button>)}
    </nav><div className="academy-lesson-panel">
      {!chapter&&<div className="academy-lesson-placeholder"><h3>Choose a chapter to begin</h3><p>Start with Chapter 1 if you're new to programming. Chapters are independent enough to revisit individual topics. Progress is recorded locally; course completion still requires a later capstone review.</p></div>}
      {chapter&&<ReviewedChapter key={chapter.id} chapter={chapter} bridge={bridge} studied={studiedIds.includes(chapter.id)} loading={Boolean(loading)} onSelect={setSelectedText} selectedText={selectedText} concept={concept} conceptNotice={conceptNotice} onExplain={explain} onAssess={onOpenAssessment} onStudy={()=>{setLoading('Saving studied marker…');bridge?.postMessage({type:'setLogicProgress',logicChapterId:chapter.id,completed:!studiedIds.includes(chapter.id)});}}/>}
    </div></div>}
  </section>;
}
