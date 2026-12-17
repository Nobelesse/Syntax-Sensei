import * as React from 'react';
import { resetLearningScroll } from './learningScroll';
import { useEffect, useRef, useState } from 'react';
import type { AcademyBridge } from './CourseAcademy';
import './python-course.css';

interface ChapterSummary {
  id:string; title:string; sequence:number; level:string; objectives:string[];
  section_count:number;example_count:number;exercise_count:number;status:string;
}
interface Glossary {id:string;term:string;name:string;meaning:string;why:string;example:string;common_mistake:string}
interface Example {id:string;title:string;code:string;expected_output:string;walkthrough:string[];line_explanations:{line:number;code:string;explanation:string}[]}
interface Exercise {id:string;difficulty:string;prompt:string;hint:string;reference_solution:string;review:string}
interface Chapter extends ChapterSummary {
  outcomes:string[];sections:{id:string;title:string;body:string}[];examples:Example[];concepts:Glossary[];exercises:Exercise[];
}
interface Course {
  title:string;chapters:ChapterSummary[];studied_ids:string[];
  capstone:{title:string;requirements:string[];architecture:string[];rubric:Record<string,number>;critical_gates:string[];starter:string;evaluation:string};
  completion_policy:string;
  mini_projects?:{after_chapter:string;title:string;brief:string;acceptance:string[]}[];
}
export function pythonChapterIdValid(id:string):boolean {return /^python-(0[1-9]|1[0-8])$/.test(id);}
export function pythonMasteredChapter(studied:boolean,passed:boolean):boolean{return studied&&passed;}
export function selectionText(value:string):string{return value.trim().slice(0,80);}

export default function PythonCourse({bridge,onBack,onOpenAssessment,onOpenLegacyPython,initialChapterId='python-01',onChapterChange}:
  {bridge:AcademyBridge;onBack:()=>void;onOpenAssessment:(id:string)=>void;onOpenLegacyPython?:()=>void;initialChapterId?:string;onChapterChange?:(id:string)=>void}) {
  const [course,setCourse]=useState<Course|null>(null);
  const [chapter,setChapter]=useState<Chapter|null>(null);
  const [selectedId,setSelectedId]=useState(initialChapterId);
  const [studied,setStudied]=useState<string[]>([]);
  const [glossary,setGlossary]=useState<Glossary|null>(null);
  const [selectedText,setSelectedText]=useState('');
  const [notice,setNotice]=useState('');
  const [error,setError]=useState('');
  const [busy,setBusy]=useState('Loading the complete offline Python curriculum…');
  const [expandedHints,setExpandedHints]=useState<string[]>([]);
  const [expandedSolutions,setExpandedSolutions]=useState<string[]>([]);
  const [showCapstone,setShowCapstone]=useState(false);
  const [overview,setOverview]=useState<{mastered_python_chapters?:string[],python_final_passed?:boolean}|null>(null);
  const selectedIdRef=useRef(selectedId);
  useEffect(()=>{
    const handler=(event:MessageEvent)=>{
      const m=event.data;if(!m||typeof m!=='object')return;
      if(m.type==='pythonIndex'){
        setCourse(m.data.course);setStudied(m.data.course.studied_ids??[]);setBusy('');
      } else if(m.type==='pythonChapter'){
        if(m.data?.chapter?.id!==selectedIdRef.current)return;
        setChapter(m.data.chapter);setBusy('');setError('');
      } else if(m.type==='pythonProgress'){
        setStudied(m.data.studied_ids??[]);setBusy('');
        bridge?.postMessage({type:'getAssessmentOverview'});
      } else if(m.type==='pythonConcept'){
        if(!m.data?.concept?.id?.startsWith(selectedIdRef.current+'-'))return;
        setGlossary(m.data.concept);setBusy('');setNotice('');
      } else if(m.type==='assessmentOverview'){
        setOverview(m.data);
      } else if(m.type==='pythonError'){
        const message=typeof m.message==='string'?m.message:'Course request failed.';
        if(m.operation==='getPythonConcept')setNotice('No reviewed definition is available for that exact selection. Try a glossary button or select a smaller term.');
        else setError(message);
        setBusy('');
      }
    };
    window.addEventListener('message',handler);
    bridge?.postMessage({type:'getPythonIndex'});
    bridge?.postMessage({type:'getPythonChapter',pythonChapterId:initialChapterId});
    bridge?.postMessage({type:'recordLearningVisit',courseId:'python',itemId:initialChapterId,visitKind:'chapter'});
    bridge?.postMessage({type:'getAssessmentOverview'});
    return ()=>window.removeEventListener('message',handler);
  },[bridge]);
  function choose(id:string){
    if(!pythonChapterIdValid(id))return;
    bridge?.postMessage({type:'recordLearningVisit',courseId:'python',itemId:id,visitKind:'chapter'});
    selectedIdRef.current=id;setSelectedId(id);onChapterChange?.(id);setChapter(null);setGlossary(null);
    setSelectedText('');setNotice('');setError('');setExpandedHints([]);setExpandedSolutions([]);
    setShowCapstone(false);setBusy('Loading reviewed chapter…');
    bridge?.postMessage({type:'getPythonChapter',pythonChapterId:id});
  }
  function explain(term:string){
    if(!term.trim()||!pythonChapterIdValid(selectedId))return;
    setGlossary(null);setNotice('');setBusy('Searching reviewed Python definitions…');
    bridge?.postMessage({type:'getPythonConcept',pythonChapterId:selectedId,term:selectionText(term)});
  }
  function toggle(list:string[], setter:(value:string[])=>void, id:string) {
    setter(list.includes(id)?list.filter(value=>value!==id):[...list,id]);
  }
  React.useLayoutEffect(() => { resetLearningScroll(); }, [selectedId]);
  const alreadyStudied=studied.includes(selectedId);
  const mastered=overview?.mastered_python_chapters??[];
  return <section className="academy python-course" aria-label="Complete Python course">
    <button type="button" className="academy-back" onClick={onBack}>← All courses</button>
    <div className="academy-eyebrow">// PHASE 03.4 · REVIEWED OFFLINE PYTHON CURRICULUM</div>
    <h1>Master <span>Python.</span></h1>
    <p className="academy-lead">Eighteen complete chapter units from zero to advanced core. Theory, tested examples, symbol explanations, practice, offline quizzes and a real-world capstone.</p>
    <div className="academy-notice" role="note">Studied and mastered are different. Mastery requires both a studied marker and a passing chapter test. Course completion is not awarded until the capstone is independently reviewed.</div>
    {onOpenLegacyPython&&<div className="python-legacy"><span>Your original three Python preview lessons and saved progress are still available.</span><button type="button" onClick={onOpenLegacyPython}>Continue saved fundamentals ↗</button></div>}
    {error&&<div className="academy-error" role="alert">{error} <button type="button" onClick={()=>choose(selectedId)}>Retry chapter</button></div>}
    {busy&&<div className="academy-loading" role="status">{busy}</div>}
    {!bridge&&<p role="alert">Open inside the Syntax-Sensei VS Code extension to load the local course.</p>}
    <div className="python-status-strip" role="status"><span>Chapters studied: {studied.length}/18</span><span>Chapters mastered: {mastered.length}/18</span><span>Final: {overview?.python_final_passed?'Passed':'Not yet passed'}</span><span>Capstone: Review required</span></div>
    <div className="python-layout">
      <nav className="python-chapters" aria-label="Python chapters">
        <h2>Python chapter library</h2>
        {course?.chapters.map(c=><button key={c.id} type="button" className={selectedId===c.id?'selected':''}
          aria-current={selectedId===c.id?'page':undefined} onClick={()=>choose(c.id)}>
          <b>{String(c.sequence).padStart(2,'0')}</b><span>{c.title}<small>{c.level}{mastered.includes(c.id)?' · ✓ Mastered':studied.includes(c.id)?' · Studied':''}</small></span>
        </button>)}
      </nav>
      <div className="python-reading">
        {chapter&&<article aria-label="Python lesson material" onMouseUp={()=>{
          if(typeof window!=='undefined')setSelectedText(selectionText(window.getSelection()?.toString()??''));
        }}>
          <div className="academy-label">CHAPTER {chapter.sequence} / 18 · {chapter.level.toUpperCase()}</div>
          <h2>{chapter.title}</h2>
          <h3>Learning objectives</h3>
          <ul>{chapter.outcomes.map((s,i)=><li key={i}>{s}</li>)}</ul>
          <h3>In-depth theory</h3>
          {chapter.sections.map(s=><section key={s.id} className="python-theory"><h4>{s.title}</h4><p>{s.body}</p></section>)}
          <h3>Verified runnable examples</h3>
          <p className="python-help">Code examples were verified against their expected output during package construction. They do not auto-run in your workspace.</p>
          {chapter.examples.map((example,i)=><section className="python-example" key={example.id}>
            <h4>Example {i+1} · {example.title}</h4>
            <pre><code>{example.code}</code></pre>
            <div className="python-output"><strong>EXPECTED OUTPUT</strong><pre>{example.expected_output}</pre></div>
            <h5>Line-by-line explanation</h5><ol className="python-lines">{example.line_explanations.map(row=><li key={row.line}><code>Line {row.line}: {row.code}</code><p>{row.explanation}</p></li>)}</ol>
            <h5>Concept walkthrough</h5><ol>{example.walkthrough.map((line,j)=><li key={j}>{line}</li>)}</ol>
            <button className="academy-open-lesson" type="button" onClick={()=>{
              if(navigator.clipboard){void navigator.clipboard.writeText(example.code).catch(()=>setNotice('Clipboard access denied. Select the code and copy it manually.'));}
              else setNotice('Select the example and copy it manually.');
            }}>Copy example code</button>
          </section>)}
          <h3>Explain This — reviewed syntax and symbols</h3>
          <p className="python-help">Select a specific word or symbol in the lesson, then choose Explain selection. Or use the reviewed chapter glossary directly. Common Python operators and punctuation also have reviewed offline definitions; unfamiliar selections are not guessed.</p>
          <div className="python-concepts">{chapter.concepts.map(c=><button key={c.id} type="button" onClick={()=>explain(c.term)} title={`Explain ${c.name}`}>{c.term}</button>)}</div>
          {selectedText&&<div className="python-selection"><span>Selected: <strong>{selectedText}</strong></span><button type="button" onClick={()=>explain(selectedText)}>Explain selection</button><button type="button" onClick={()=>setSelectedText('')} aria-label="Clear text selection">×</button></div>}
          {notice&&<p role="status" className="python-help">{notice}</p>}
          {glossary&&<div className="python-definition" aria-live="polite"><div className="academy-label">REVIEWED OFFLINE CONCEPT</div><h4>{glossary.term} — {glossary.name}</h4><p><strong>Meaning:</strong> {glossary.meaning}</p><p><strong>Why it is used:</strong> {glossary.why}</p><p><strong>Common mistake:</strong> {glossary.common_mistake}</p></div>}
          <h3>Practice laboratory</h3>
          <p className="python-help">Solve each exercise in VS Code. Hints and reference solutions are optional; no learner code executes automatically.</p>
          {chapter.exercises.map(ex=><section className="python-exercise" key={ex.id}>
            <span className="academy-label">{ex.difficulty.toUpperCase()}</span><h4>{ex.prompt}</h4>
            <div className="python-actions"><button type="button" onClick={()=>toggle(expandedHints,setExpandedHints,ex.id)}>{expandedHints.includes(ex.id)?'Hide':'Reveal'} hint</button><button type="button" onClick={()=>toggle(expandedSolutions,setExpandedSolutions,ex.id)}>{expandedSolutions.includes(ex.id)?'Hide':'Reveal'} reference solution</button></div>
            {expandedHints.includes(ex.id)&&<p><strong>Hint:</strong> {ex.hint}</p>}
            {expandedSolutions.includes(ex.id)&&<div><pre><code>{ex.reference_solution}</code></pre><p className="python-help">{ex.review}</p></div>}
          </section>)}
          {course?.mini_projects?.filter(m=>m.after_chapter===selectedId).map(project=><section className="python-project" key={project.after_chapter}>
            <div className="academy-label">INTEGRATED MINI-PROJECT</div><h3>{project.title}</h3><p>{project.brief}</p><h4>Acceptance checklist</h4><ul>{project.acceptance.map((requirement,i)=><li key={i}>{requirement}</li>)}</ul>
          </section>)}
          <h3>Check your understanding</h3>
          <div className="python-actions">
            <button type="button" onClick={()=>onOpenAssessment(`${chapter.id}-quiz`)}>Take lesson quiz · 5 questions ↗</button>
            <button type="button" onClick={()=>onOpenAssessment(`${chapter.id}-test`)}>Take chapter test · 15 questions ↗</button>
          </div>
          <button type="button" className="academy-complete" disabled={Boolean(busy)} onClick={()=>{
            setBusy('Saving Python study progress…');bridge?.postMessage({type:'setPythonProgress',pythonChapterId:selectedId,completed:!alreadyStudied});
          }}>{alreadyStudied?'✓ Chapter studied — undo':'Mark chapter studied'}</button>
          <p className="python-help">Marking a chapter studied does not award mastery without a passing chapter test.</p>
        </article>}
        {course&&<div className="python-capstone"><h2>Course finale & capstone</h2>
          <div className="python-actions"><button type="button" onClick={()=>onOpenAssessment('python-final')}>Take final exam · 36 questions ↗</button><button type="button" onClick={()=>setShowCapstone(s=>!s)}>{showCapstone?'Hide':'View'} capstone brief</button></div>
          {showCapstone&&<section className="python-project"><h3>{course.capstone.title}</h3><p>{course.capstone.evaluation}</p><h4>Required functionality</h4><ul>{course.capstone.requirements.map((x,i)=><li key={i}>{x}</li>)}</ul><h4>Architecture</h4><ul>{course.capstone.architecture.map((x,i)=><li key={i}>{x}</li>)}</ul><h4>Critical review gates</h4><ul>{course.capstone.critical_gates.map((x,i)=><li key={i}>{x}</li>)}</ul><h4>Starter</h4><pre><code>{course.capstone.starter}</code></pre><h4>Evaluation rubric</h4><ul>{Object.entries(course.capstone.rubric).map(([key,val])=><li key={key}>{key.replaceAll('_',' ')}: {val}%</li>)}</ul></section>}
          <p className="python-help">The final examination and capstone are distinct. No external certificate or completed-course badge is awarded automatically.</p>
        </div>}
      </div>
    </div>
  </section>;
}
