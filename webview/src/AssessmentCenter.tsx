import { useEffect, useRef, useState } from 'react';
import type { AcademyBridge } from './CourseAcademy';
import { resetLearningScroll } from './learningScroll';
import './assessment-center.css';

export type AnswerValue = string | string[];
export interface AssessmentQuestion {
  id: string;
  type: 'single_choice' | 'multiple_choice' | 'true_false' | 'fill_blank' | 'predict_output' | 'find_bug';
  prompt: string;
  topic: string;
  points: number;
  choices?: {id:string;text:string}[];
}
export interface AssessmentMeta {
  id: string; course_id: string; chapter_id: string | null; title: string;
  kind: 'lesson_quiz' | 'chapter_test' | 'course_final';
  question_count: number; passing_percent: number; status: string;
}
interface ReviewedAnswer {
  question_id: string; topic: string; correct: boolean; chosen: AnswerValue | null;
  correct_answer: AnswerValue; choices: {id:string;text:string}[]; explanation: string;
}
interface Attempt {
  attempt_id: string; assessment_id: string; title: string; status: string;
  started_at: string; submitted_at: string | null; earned_points: number | null;
  total_points: number | null; passed: boolean | null; passing_percent: number;
  questions: AssessmentQuestion[]; review?: ReviewedAnswer[];
}
interface HistoryItem { attempt_id:string; assessment_id:string; submitted_at:string; earned_points:number; total_points:number; passed:boolean }
interface Overview { mastered_logic_chapters:string[]; weak_topics:{topic:string;correct:number;attempted:number;accuracy_percent:number}[];
  submitted_attempt_count:number; logic_final_passed:boolean;course_completion:string;
  mastered_c_chapters?:string[];c_final_passed?:boolean;
  mastered_cpp_chapters?:string[];cpp_final_passed?:boolean;
  mastered_java_chapters?:string[];java_final_passed?:boolean;
  mastered_r_chapters?:string[];r_final_passed?:boolean;
  mastered_python_chapters?:string[];python_final_passed?:boolean;python_capstone_status?:string }

export function answeredCount(questions: AssessmentQuestion[], answers: Record<string,AnswerValue>): number {
  return questions.filter(q => {
    const answer=answers[q.id];
    return Array.isArray(answer)?answer.length>0:typeof answer==='string'&&answer.trim().length>0;
  }).length;
}
export function formatAnswer(value: AnswerValue | null | undefined, choices: {id:string;text:string}[] = []): string {
  if (value==null || (Array.isArray(value)&&!value.length) || value==='') return 'Not answered';
  const byId = (v:string) => choices.find(x=>x.id===v)?.text ?? v;
  return Array.isArray(value)?value.map(byId).join(' · '):byId(value);
}
export function percent(earned: number, total: number): number { return total>0?Math.round(100*earned/total):0; }

export default function AssessmentCenter({bridge,onBack,initialAssessmentId}:{bridge:AcademyBridge;onBack:()=>void;initialAssessmentId?:string|null}) {
  const [items,setItems]=useState<AssessmentMeta[]>([]);
  const [attempt,setAttempt]=useState<Attempt|null>(null);
  const [answers,setAnswers]=useState<Record<string,AnswerValue>>({});
  const [history,setHistory]=useState<HistoryItem[]>([]);
  const [overview,setOverview]=useState<Overview|null>(null);
  const [busy,setBusy]=useState('Loading offline assessments…');
  const [error,setError]=useState('');
  const [showResults,setShowResults]=useState(false);
  const [confirmIncomplete,setConfirmIncomplete]=useState(false);
  const startedInitial=useRef(false);
  const activeAttemptId=useRef('');
  useEffect(() => { resetLearningScroll(); }, [attempt?.attempt_id,attempt?.status]);

  useEffect(()=>{
    const onMessage=(event:MessageEvent)=>{
      const m=event.data;
      if(!m||typeof m!=='object')return;
      if(m.type==='assessmentCatalog') { setItems(m.data?.assessments??[]);setBusy(''); }
      else if(m.type==='assessmentOverview') setOverview(m.data);
      else if(m.type==='assessmentHistory') setHistory(m.data?.attempts??[]);
      else if(m.type==='assessmentStarted') {
        setAttempt(m.data.attempt);activeAttemptId.current=m.data.attempt.attempt_id;
        setAnswers({});setShowResults(false);setConfirmIncomplete(false);setError('');setBusy('');
      } else if(m.type==='assessmentResult') {
        if(m.data?.attempt?.attempt_id!==activeAttemptId.current)return;
        setAttempt(m.data.attempt);setShowResults(true);setBusy('');setError('');
        bridge?.postMessage({type:'getAssessmentOverview'});
        bridge?.postMessage({type:'getAssessmentHistory'});
      } else if(m.type==='assessmentLoaded') {
        if(m.data?.attempt?.attempt_id!==activeAttemptId.current)return;
        setAttempt(m.data.attempt);setShowResults(m.data.attempt.status==='submitted');setBusy('');setError('');
      } else if(m.type==='assessmentError') {
        setError(typeof m.message==='string'?m.message:'The assessment request failed.');setBusy('');
      }
    };
    window.addEventListener('message',onMessage);
    bridge?.postMessage({type:'getAssessments'});
    bridge?.postMessage({type:'getAssessmentOverview'});
    bridge?.postMessage({type:'getAssessmentHistory'});
    if(initialAssessmentId&&!startedInitial.current) {
      startedInitial.current=true;
      setBusy('Preparing your local assessment…');
      bridge?.postMessage({type:'startAssessment',assessmentId:initialAssessmentId});
    }
    return ()=>window.removeEventListener('message',onMessage);
  },[bridge,initialAssessmentId]);

  function start(id:string) {
    if(busy)return;
    setError('');setBusy('Creating a new saved attempt…');
    bridge?.postMessage({type:'startAssessment',assessmentId:id});
  }
  function reviewSaved(attemptId:string) {
    if(busy)return;
    activeAttemptId.current=attemptId;
    setError('');setBusy('Loading saved attempt review…');
    bridge?.postMessage({type:'getAssessmentAttempt',attemptId});
  }
  function updateAnswer(id:string,value:AnswerValue) {
    setAnswers(current=>({...current,[id]:value}));setConfirmIncomplete(false);
  }
  function submit() {
    if(!attempt||busy||attempt.status!=='in_progress')return;
    const missing=attempt.questions.length-answeredCount(attempt.questions,answers);
    if(missing>0&&!confirmIncomplete){setConfirmIncomplete(true);return;}
    setBusy('Saving and scoring your assessment locally…');setError('');
    bridge?.postMessage({type:'submitAssessment',attemptId:attempt.attempt_id,answers});
  }
  const logicQuiz=items.filter(a=>a.course_id==='logic'&&a.kind==='lesson_quiz');
  const chapterTests=items.filter(a=>a.course_id==='logic'&&a.kind==='chapter_test');
  const final=items.filter(a=>a.kind==='course_final'&&a.course_id==='logic');
  const pythonFinal=items.filter(a=>a.kind==='course_final'&&a.course_id==='python');
  const pythonQuizzes=items.filter(a=>a.course_id==='python'&&a.kind==='lesson_quiz'&&a.status==='reviewed_available');
  const pythonTests=items.filter(a=>a.course_id==='python'&&a.kind==='chapter_test');
  const cQuizzes=items.filter(a=>a.course_id==='c'&&a.kind==='lesson_quiz'&&a.status==='reviewed_available');
  const cTests=items.filter(a=>a.course_id==='c'&&a.kind==='chapter_test');
  const cFinal=items.filter(a=>a.course_id==='c'&&a.kind==='course_final');
  const cppQuizzes=items.filter(a=>a.course_id==='cpp'&&a.kind==='lesson_quiz'&&a.status==='reviewed_available');
  const cppTests=items.filter(a=>a.course_id==='cpp'&&a.kind==='chapter_test');
  const cppFinal=items.filter(a=>a.course_id==='cpp'&&a.kind==='course_final');
  const javaQuizzes=items.filter(a=>a.course_id==='java'&&a.kind==='lesson_quiz'&&a.status==='reviewed_available');
  const javaTests=items.filter(a=>a.course_id==='java'&&a.kind==='chapter_test');
  const javaFinal=items.filter(a=>a.course_id==='java'&&a.kind==='course_final');
  const rQuizzes=items.filter(a=>a.course_id==='r'&&a.kind==='lesson_quiz'&&a.status==='reviewed_available');
  const rTests=items.filter(a=>a.course_id==='r'&&a.kind==='chapter_test');
  const rFinal=items.filter(a=>a.course_id==='r'&&a.kind==='course_final');
  const previews=items.filter(a=>a.status==='preview_only');
  const selected=items.find(a=>a.id===attempt?.assessment_id);
  const submitted=attempt?.status==='submitted';
  return <section className="academy assessment-center" aria-label="Assessment Center">
    <button className="academy-back" type="button" onClick={onBack}>← Course Academy</button>
    <div className="academy-eyebrow">// PHASE 03 · UNIVERSAL ASSESSMENTS · OFFLINE</div>
    <h1>Assessment <span>Center.</span></h1>
    <p className="academy-lead">Test what you know with deterministic grading, detailed explanations, saved results and retakes. No Ollama or internet required.</p>
    <div className="academy-notice" role="note"><b>Course coverage:</b> Full question banks are available for the 12 Programming Logic chapters and their final examination. Python now offers <b>18 chapter quizzes, 18 chapter tests and a 36-question final</b>. C offers 17 chapter quizzes, 17 chapter tests and a 34-question final. C++ and Java each offer 18 chapter quizzes, 18 chapter tests and a 36-question final. R adds 17 chapter quizzes, 17 chapter tests and a 34-question final. The other seven technology tracks offer introductory quizzes only; their full exams will arrive with their complete courses. A final exam pass is not a capstone or course-completion certificate.</div>
    {!bridge&&<p role="alert">Open this from the VS Code extension to connect to the local assessment backend.</p>}
    {error&&<div className="academy-error" role="alert">{error}<button type="button" onClick={()=>setError('')}>Dismiss</button></div>}
    {busy&&<p className="academy-loading" role="status">{busy}</p>}
    {attempt ? <div className="assessment-session">
      <div className="assessment-session-head">
        <div><div className="academy-label">{selected?.kind==='course_final'?'FINAL EXAM':selected?.kind==='chapter_test'?'CHAPTER TEST':'LESSON QUIZ'}</div><h2>{attempt.title}</h2>
          <p>{attempt.questions.length} questions · passing mark {attempt.passing_percent}% · attempt saved locally</p></div>
        <button type="button" onClick={()=>{setAttempt(null);activeAttemptId.current='';setShowResults(false);setError('');}}>← All assessments</button>
      </div>
      {submitted ? <div className="assessment-results" aria-live="polite">
        <h3>{attempt.passed?'✓ Assessment passed':'Assessment needs revision'}</h3>
        <p className="assessment-score">{attempt.earned_points}/{attempt.total_points} points · {percent(attempt.earned_points??0,attempt.total_points??0)}%</p>
        <p>Review each question and its explanation below. Your previous attempt is preserved. Retakes create a separate record.</p>
        <div className="assessment-actions"><button type="button" onClick={()=>start(attempt.assessment_id)} disabled={Boolean(busy)}>Start retake</button><button type="button" onClick={()=>setShowResults(x=>!x)}>{showResults?'Hide detailed review':'Show detailed review'}</button></div>
        {showResults&&attempt.review?.map((r,i)=><article key={r.question_id} className="assessment-review-item">
          <h4>Q{i+1} · {r.correct?'✓ Correct':'✕ Needs review'} · {r.topic}</h4>
          <p className="assessment-prompt">{attempt.questions[i]?.prompt??''}</p>
          <p><b>Your answer:</b> {formatAnswer(r.chosen,r.choices)}</p>
          <p><b>Correct answer:</b> {formatAnswer(r.correct_answer,r.choices)}</p>
          <p><b>Why:</b> {r.explanation}</p>
        </article>)}
      </div> : <>
        <div className="assessment-progress" role="status">Answered {answeredCount(attempt.questions,answers)} of {attempt.questions.length} · Unanswered responses count as incorrect when submitted.</div>
        {attempt.questions.map((q,i)=><article key={q.id} className="assessment-question">
          <div className="academy-label">QUESTION {i+1} OF {attempt.questions.length} · {q.type.replaceAll('_',' ').toUpperCase()} · {q.points} POINT</div>
          <h3>{q.topic}</h3><p className="assessment-prompt">{q.prompt}</p>
          {q.type==='true_false'?<fieldset className="assessment-options"><legend>Choose true or false</legend>{['true','false'].map(value=><label key={value}><input type="radio" name={q.id} value={value} checked={answers[q.id]===value} onChange={()=>updateAnswer(q.id,value)}/><span>{value==='true'?'True':'False'}</span></label>)}</fieldset>
          :q.choices?.length?<fieldset className="assessment-options"><legend>{q.type==='multiple_choice'?'Select both correct answers':'Select one answer'}</legend>{q.choices.map(choice=><label key={choice.id}>
            <input type={q.type==='multiple_choice'?'checkbox':'radio'} name={q.id} value={choice.id}
              checked={q.type==='multiple_choice'?Array.isArray(answers[q.id])&&(answers[q.id] as string[]).includes(choice.id):answers[q.id]===choice.id}
              onChange={e=>{if(q.type==='multiple_choice'){
                const old=Array.isArray(answers[q.id])?answers[q.id] as string[]:[];
                updateAnswer(q.id,e.target.checked?[...old,choice.id]:old.filter(id=>id!==choice.id));
              }else updateAnswer(q.id,choice.id);}}/><span>{choice.text}</span></label>)}</fieldset>
          :<label className="assessment-written"><span>{q.type==='predict_output'?'Write the exact expected result':'Enter the exact symbol or term'}</span>
            <textarea rows={q.type==='predict_output'?3:2} maxLength={1200}
              value={typeof answers[q.id]==='string'?answers[q.id] as string:''}
              onChange={e=>updateAnswer(q.id,e.target.value)} placeholder="Enter your answer"/>
            <small>Whitespace and letter case are normalized for grading, but the requested value must otherwise match. No AI-based grading.</small></label>}
        </article>)}
        {confirmIncomplete&&<p className="assessment-warning" role="alert">Some questions are unanswered. Select Submit again to score this attempt anyway.</p>}
        <div className="assessment-actions"><button type="button" disabled={Boolean(busy)} className="academy-complete" onClick={submit}>{confirmIncomplete?'Confirm incomplete submission':'Submit and view detailed results'}</button></div>
      </>}
    </div> : <>
      <section className="assessment-overview" aria-label="Results overview"><h2>My Assessment Progress</h2>
        <p>{overview?.submitted_attempt_count??0} submitted attempts · {overview?.mastered_logic_chapters?.length??0} of 12 logic chapters mastered · Logic final: {overview?.logic_final_passed?'Passed':'Not passed'}</p>
        <p>{overview?.mastered_python_chapters?.length??0} of 18 Python chapters mastered · Python final: {overview?.python_final_passed?'Passed':'Not passed'} · Capstone requires review</p>
        <p>{overview?.mastered_c_chapters?.length??0} of 17 C chapters mastered · C final: {overview?.c_final_passed?'Passed':'Not passed'} · Capstone requires review</p>
        <p>{overview?.mastered_cpp_chapters?.length??0} of 18 C++ chapters mastered · C++ final: {overview?.cpp_final_passed?'Passed':'Not passed'} · Capstone requires independent review</p>
        <p>{overview?.mastered_java_chapters?.length??0} of 18 Java chapters mastered · Java final: {overview?.java_final_passed?'Passed':'Not passed'} · Capstone requires independent review</p>
        <p>{overview?.mastered_r_chapters?.length??0} of 17 R chapters mastered · R final: {overview?.r_final_passed?'Passed':'Not passed'} · Capstone requires independent review</p>
        <p className="academy-help">Mastery requires both a studied chapter marker and a passing chapter test. A passed final never awards course completion without the capstone.</p>
        {overview?.weak_topics?.length?<details><summary>Topics to revise ({overview.weak_topics.length})</summary><ul>{overview.weak_topics.slice(0,12).map(t=><li key={t.topic}>{t.topic} — {t.accuracy_percent}% ({t.correct}/{t.attempted})</li>)}</ul></details>:<p className="academy-help">No weak topics recorded yet. Take an assessment to begin tracking them.</p>}
        {history.length>0&&<details><summary>Previous attempts ({history.length} most recent)</summary><ul>{history.slice(0,30).map(h=><li key={h.attempt_id}>{h.assessment_id} — {h.earned_points}/{h.total_points} — {h.passed?'Passed':'Needs revision'} · {new Date(h.submitted_at).toLocaleString()} <button type="button" disabled={Boolean(busy)} onClick={()=>reviewSaved(h.attempt_id)}>Review explanations</button></li>)}</ul></details>}
      </section>
      {([["Logic lesson quizzes",logicQuiz],["Logic chapter tests",chapterTests],["Programming Logic final",final],["Python · lesson quizzes",pythonQuizzes],["Python · chapter tests",pythonTests],["Python · final examination",pythonFinal],["C · lesson quizzes",cQuizzes],["C · chapter tests",cTests],["C · final examination",cFinal],["C++ · lesson quizzes",cppQuizzes],["C++ · chapter tests",cppTests],["C++ · final examination",cppFinal],["Java · lesson quizzes",javaQuizzes],["Java · chapter tests",javaTests],["Java · final examination",javaFinal],["R · lesson quizzes",rQuizzes],["R · chapter tests",rTests],["R · final examination",rFinal],["12 original introductory previews",previews]] as [string,AssessmentMeta[]][]).map(([heading,group])=><details className="assessment-group" key={heading} open={heading==='Logic lesson quizzes'}>
        <summary>{heading} ({group.length})</summary>
        <div className="assessment-list">{group.map(a=><div className="assessment-list-entry" key={a.id}><div><strong>{a.title}</strong><small>{a.question_count} questions · pass {a.passing_percent}% · {a.status==='preview_only'?'Introduction only':'Reviewed course material'}</small></div><button type="button" disabled={Boolean(busy)} onClick={()=>start(a.id)}>Start / Retake</button></div>)}</div>
      </details>)}
    </>}
  </section>;
}
