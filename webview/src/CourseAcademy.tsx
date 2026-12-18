import * as React from 'react';
import { useEffect, useRef, useState } from 'react';
import './course-academy.css';
import LogicFoundation from './LogicFoundation';
import AssessmentCenter from './AssessmentCenter';
import PythonCourse from './PythonCourse';
import CCourse from './CCourse';
import CppCourse from './CppCourse';
import JavaCourse from './JavaCourse';
import RCourse from './RCourse';
import { resetLearningScroll } from './learningScroll';
import type { LearningVisit } from './learningProgress';

export type AcademyBridge = { postMessage(message: object): void } | undefined;
export interface CourseSummary {
  id: string; name: string; category: string; description: string;
  total_chapters: number; lesson_count_available: number; status: 'preview'; badge: string;
}
interface Chapter { id: string; title: string; sequence: number; status: 'preview' | 'planned'; lesson_ids: string[] }
interface CourseDetail extends CourseSummary { chapters: Chapter[] }
interface CourseLesson {
  id: string; course_id: string; chapter_id: string; title: string; summary: string; code: string;
  expected_output: string; explanation: string[]; exercise: string; status: 'preview'; version: number;
  concept_ids: string[]; reading_level: string;
}
interface Concept { term: string; name: string; meaning: string; example: string; course_id: string }

// Custom local icons convey recognizable technology identities and work offline.
// This is deliberately iconography rather than copied third-party trademark assets.
export function TrackIcon({ id }: { id: string }) {
  const className = `academy-track-icon academy-icon-${id}`;
  if (id === 'python') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="Python inspired intertwined snakes"><path d="M30 6h10c6 0 9 4 9 10v12H25c-7 0-10 4-10 10v3H9V30c0-8 5-12 14-12h14v-4H24V6z" fill="#4688b9"/><circle cx="39" cy="13" r="2" fill="#fff"/><path d="M34 58H24c-6 0-9-4-9-10V36h24c7 0 10-4 10-10v-3h6v11c0 8-5 12-14 12H27v4h13v8z" fill="#f3c84b"/><circle cx="25" cy="51" r="2" fill="#fff"/></svg>;
  if (id === 'java') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="Java coffee cup"><path d="M32 6c-12 7 10 10-1 19M43 11c-7 5 7 8-1 13" stroke="#eb7c61" strokeWidth="3.5" strokeLinecap="round" fill="none"/><path d="M14 29h34v12c0 10-7 15-17 15S14 50 14 41V29z" fill="none" stroke="#5dd1e5" strokeWidth="4"/><path d="M48 31h5c10 0 8 13-5 14" fill="none" stroke="#5dd1e5" strokeWidth="4"/><path d="M10 59h44" stroke="#5dd1e5" strokeWidth="3" strokeLinecap="round"/></svg>;
  if (id === 'c' || id === 'cpp') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label={id==='c'?'C programming hexagon':'C++ programming hexagon'}><path d="M32 3 57 17v30L32 61 7 47V17z" fill={id==='c'?'#3675b4':'#366aba'}/><path d="M32 7 53 19v26L32 57 11 45V19z" stroke="#a5b9fc" fill="none" strokeWidth="1.5"/><text x={id==='c'?'32':'25'} y="41" fill="#fff" textAnchor="middle" fontWeight="900" fontSize="34" fontFamily="Segoe UI, sans-serif">C</text>{id==='cpp'&&<text x="46" y="32" fill="#fff" textAnchor="middle" fontSize="14" fontWeight="bold">++</text>}</svg>;
  if (id === 'r') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="R programming oval"><ellipse cx="30" cy="28" rx="28" ry="20" fill="#b7c2d5"/><ellipse cx="31" cy="27" rx="19" ry="12" fill="#16243b"/><text x="34" y="54" fill="#62b0f2" textAnchor="middle" fontFamily="Arial" fontSize="38" fontWeight="900">R</text></svg>;
  if (id === 'javascript') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="JavaScript yellow square"><rect x="5" y="5" width="54" height="54" rx="5" fill="#f4dc4e"/><text x="31" y="48" fill="#141a29" textAnchor="middle" fontSize="27" fontWeight="900" fontFamily="Arial">JS</text></svg>;
  if (id === 'html' || id === 'css') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label={id==='html'?'HTML5 shield':'CSS shield'}><path d="M8 4h48l-4 49-20 7-20-7z" fill={id==='html'?'#e97839':'#368fcf'}/><path d="M32 9h19l-3 40-16 6z" fill="rgba(255,255,255,.12)"/><text x="32" y="43" fontSize="31" fontWeight="900" fontFamily="Arial" fill="#fff" textAnchor="middle">{id==='html'?'5':'3'}</text></svg>;
  if (id === 'sql') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="SQL database"><ellipse cx="32" cy="13" rx="23" ry="9" fill="#5fd1db"/><path d="M9 13v37c0 13 46 13 46 0V13M9 26c0 13 46 13 46 0M9 39c0 13 46 13 46 0" fill="none" stroke="#5fd1db" strokeWidth="4"/><path d="M9 13c0 12 46 12 46 0" fill="none" stroke="#13324e" strokeWidth="2"/></svg>;
  if (id === 'excel') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="Excel workbook"><rect x="19" y="7" width="39" height="50" rx="4" fill="#167a50"/><path d="M36 7v50M19 23h39M19 39h39" stroke="#7ccaa3" strokeWidth="2"/><rect x="5" y="16" width="38" height="32" rx="3" fill="#146641"/><text x="24" y="41" textAnchor="middle" fontFamily="Arial" fontWeight="900" fontSize="26" fill="#fff">X</text></svg>;
  if (id === 'powerbi') return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="Power BI bars"><rect x="5" y="33" width="12" height="26" rx="6" fill="#efc540"/><rect x="18" y="22" width="12" height="37" rx="6" fill="#f3bb2b"/><rect x="31" y="10" width="12" height="49" rx="6" fill="#f6a90f"/><rect x="44" y="4" width="12" height="55" rx="6" fill="#f7dc69"/></svg>;
  return <svg className={className} viewBox="0 0 64 64" role="img" aria-label="Statistics sigma"><rect x="4" y="4" width="56" height="56" rx="15" fill="#29235a"/><text x="32" y="47" textAnchor="middle" fontSize="47" fontWeight="600" fill="#78ebec" fontFamily="Georgia">Σ</text></svg>;
}

export function courseCatalogIsValid(data: { courses?: CourseSummary[] } | undefined): boolean {
  return Array.isArray(data?.courses) && data.courses.length === 12 &&
    new Set(data.courses.map(c => c.id)).size === 12;
}

export function introductoryLessonLabel(completed: boolean): string {
  return `${completed ? '✓ ' : ''}Open introductory lesson ↗`;
}

export default function CourseAcademy({ bridge, onOpenLegacyPython, initialResume }: { bridge: AcademyBridge; onOpenLegacyPython?: () => void; initialResume?: LearningVisit|null }) {
  const [showLogic, setShowLogic] = useState(false);
  const [showPython, setShowPython] = useState(false);
  const [showC,setShowC]=useState(false);
  const [showCpp,setShowCpp]=useState(false);
  const [showJava,setShowJava]=useState(false);
  const [showR,setShowR]=useState(false);
  const [cppChapterId,setCppChapterId]=useState(initialResume?.kind==='chapter'&&initialResume.course_id==='cpp'?initialResume.item_id:'cpp-01');
  const [rChapterId,setRChapterId]=useState(initialResume?.kind==='chapter'&&initialResume.course_id==='r'?initialResume.item_id:'r-01');
  const [javaChapterId,setJavaChapterId]=useState(initialResume?.kind==='chapter'&&initialResume.course_id==='java'?initialResume.item_id:'java-01');
  const [cChapterId,setCChapterId]=useState(initialResume?.kind==='chapter'&&initialResume.course_id==='c'?initialResume.item_id:'c-01');
  const [pythonChapterId,setPythonChapterId]=useState(initialResume?.kind==='chapter'&&initialResume.course_id==='python'?initialResume.item_id:'python-01');
  const [logicChapterId,setLogicChapterId]=useState<string|null>(initialResume?.kind==='chapter'&&initialResume.course_id==='logic'?initialResume.item_id:null);
  const [showAssessments,setShowAssessments] = useState(false);
  const [initialAssessmentId,setInitialAssessmentId] = useState<string|null>(null);
  const [courses, setCourses] = useState<CourseSummary[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<string | null>(null);
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [lesson, setLesson] = useState<CourseLesson | null>(null);
  const [concepts, setConcepts] = useState<Concept[]>([]);
  const [completedIds, setCompletedIds] = useState<string[]>([]);
  const [currentConcept, setCurrentConcept] = useState<Concept | null>(null);
  const [selectedText, setSelectedText] = useState('');
  const [loading, setLoading] = useState('');
  const [error, setError] = useState('');
  const [conceptNotice, setConceptNotice] = useState('');
  const selectedCourseRef = useRef<string | null>(null);
  const selectedLessonRef = useRef<string | null>(null);

  useEffect(() => {
    const handler = (event: MessageEvent) => {
      const m = event.data;
      if (!m || typeof m !== 'object') return;
      if (m.type === 'courseCatalog') {
        if (!courseCatalogIsValid(m.data)) { setError('Course catalog is incomplete. Please check backend logs.'); return; }
        setCourses(m.data.courses);
        setLoading('');
      } else if (m.type === 'courseDetail') {
        const payload = m.data as {course:CourseDetail;completed_ids:string[]};
        if (payload.course.id !== selectedCourseRef.current) return;
        setCourse(payload.course); setCompletedIds(payload.completed_ids); setLoading('');
      } else if (m.type === 'courseLesson') {
        const payload = m.data as {lesson:CourseLesson;concepts:Concept[];completed:boolean};
        if (payload.lesson.id !== selectedLessonRef.current) return;
        setLesson(payload.lesson); setConcepts(payload.concepts); setCurrentConcept(null); setLoading('');
      } else if (m.type === 'courseProgress') {
        const payload = m.data as {course_id:string;completed_ids:string[]};
        if (payload.course_id !== selectedCourseRef.current) return;
        setCompletedIds(payload.completed_ids); setLoading('');
      } else if (m.type === 'courseConcept') {
        const payload = m.data as {concept:Concept};
        if (payload.concept.course_id !== selectedCourseRef.current) return;
        setCurrentConcept(payload.concept); setLoading(''); setError('');
      } else if (m.type === 'courseError') {
        if (m.operation === 'getReviewedConcept') {
          setConceptNotice('A reviewed definition is not yet available for that selection. Try one of the glossary terms above. The wider Explain Anything feature is scheduled for later milestones.');
        } else {
          setError(typeof m.message === 'string' ? m.message : 'Course request failed.');
        }
        setLoading('');
      }
    };
    window.addEventListener('message', handler);
    setLoading('Loading offline course catalog…');
    bridge?.postMessage({type:'getCourses'});
    return () => window.removeEventListener('message', handler);
  }, [bridge]);

  useEffect(() => {
    if(!initialResume) return;
    if(initialResume.kind==='assessment') {
      setShowAssessments(true);
    } else if(initialResume.course_id==='python') {
      setShowPython(true);
    } else if(initialResume.course_id==='c') {
      setShowC(true);
    } else if(initialResume.course_id==='cpp') {
      setShowCpp(true);
    } else if(initialResume.course_id==='r') {
      setShowR(true);
    } else if(initialResume.course_id==='java') {
      setShowJava(true);
    } else if(initialResume.course_id==='logic') {
      setShowLogic(true);
    } else {
      chooseCourse(initialResume.course_id);
      if(initialResume.kind==='lesson') {
        selectedLessonRef.current=initialResume.item_id;
        bridge?.postMessage({type:'getCourseLesson',courseLessonId:initialResume.item_id});
      }
    }
  }, []);

  React.useLayoutEffect(() => {
    resetLearningScroll();
  }, [showAssessments,showPython,showC,showCpp,showJava,showR,showLogic,selectedCourse,lesson?.id]);

  function chooseCourse(id: string) {
    if(id==='r'){bridge?.postMessage({type:'recordLearningVisit',courseId:'r',itemId:'r',visitKind:'course'});setShowR(true);return;}
    if(id==='java'){bridge?.postMessage({type:'recordLearningVisit',courseId:'java',itemId:'java',visitKind:'course'});setShowJava(true);return;}
    if(id==='cpp'){bridge?.postMessage({type:'recordLearningVisit',courseId:'cpp',itemId:'cpp',visitKind:'course'});setShowCpp(true);return;}
    if(id==='c'){bridge?.postMessage({type:'recordLearningVisit',courseId:'c',itemId:'c',visitKind:'course'});setShowC(true);return;}
    if(id==='python'){bridge?.postMessage({type:'recordLearningVisit',courseId:'python',itemId:'python',visitKind:'course'});setShowPython(true);return;}
    bridge?.postMessage({type:'recordLearningVisit',courseId:id,itemId:id,visitKind:'course'});
    selectedCourseRef.current=id; selectedLessonRef.current=null;
    setSelectedCourse(id); setCourse(null); setLesson(null); setConcepts([]); setCurrentConcept(null);
    setSelectedText(''); setError(''); setConceptNotice(''); setLoading('Loading chapter outline…');
    bridge?.postMessage({type:'getCourse',courseId:id});
  }
  function openLesson(id: string) {
    const lessonCourse=selectedCourse;
    if(lessonCourse) bridge?.postMessage({type:'recordLearningVisit',courseId:lessonCourse,itemId:id,visitKind:'lesson'});
    selectedLessonRef.current=id;
    setLesson(null); setConcepts([]); setCurrentConcept(null); setSelectedText(''); setConceptNotice(''); setError('');
    setLoading('Loading the reviewed introductory lesson…');
    bridge?.postMessage({type:'getCourseLesson',courseLessonId:id});
  }
  function explain(term: string) {
    if (!selectedCourse || !term.trim()) return;
    setCurrentConcept(null); setConceptNotice(''); setError(''); setLoading('Looking up reviewed explanation…');
    bridge?.postMessage({type:'getReviewedConcept',courseId:selectedCourse,term:term.trim()});
  }
  function getSelection() {
    const term=window.getSelection()?.toString().trim().slice(0,80)??'';
    if (term) setSelectedText(term);
  }
  const completed=lesson ? completedIds.includes(lesson.id) : false;
  const thisCourse = courses.find(c=>c.id===selectedCourse);

  if (showAssessments) return <AssessmentCenter bridge={bridge} initialAssessmentId={initialAssessmentId} onBack={()=>{setShowAssessments(false);setInitialAssessmentId(null);}}/>;
  if (showR) return <RCourse bridge={bridge} onBack={()=>setShowR(false)} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}} initialChapterId={rChapterId} onChapterChange={setRChapterId}/>;
  if (showJava) return <JavaCourse bridge={bridge} onBack={()=>setShowJava(false)} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}} initialChapterId={javaChapterId} onChapterChange={setJavaChapterId}/>;
  if (showCpp) return <CppCourse bridge={bridge} onBack={()=>setShowCpp(false)} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}} initialChapterId={cppChapterId} onChapterChange={setCppChapterId}/>;
  if (showC) return <CCourse bridge={bridge} onBack={()=>setShowC(false)} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}} initialChapterId={cChapterId} onChapterChange={setCChapterId}/>;
  if (showPython) return <PythonCourse bridge={bridge} onBack={()=>setShowPython(false)} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}} onOpenLegacyPython={onOpenLegacyPython} initialChapterId={pythonChapterId} onChapterChange={setPythonChapterId}/>;
  if (showLogic) return <LogicFoundation bridge={bridge} onBack={()=>setShowLogic(false)} initialChapterId={logicChapterId} onOpenAssessment={id=>{setInitialAssessmentId(id);setShowAssessments(true);}}/>;
  return <section className="academy" aria-label="Phase 3 course academy">
    <div className="academy-eyebrow">// PHASE 03 · UNIVERSAL LEARNING ENGINE</div>
    <h1>Explore your <span>learning universe.</span></h1>
    <p className="academy-lead">Twelve approved learning tracks. Python, C, C++, Java and R are complete offline courses (18, 17, 18, 18 and 17 chapters), and Programming Logic includes reviewed chapters and assessments. The other seven tracks have introductory previews only; complete courses arrive in later approved milestones.</p>
    <div className="academy-notice" role="note"><strong>Phase 3.8</strong> · Complete Python (18) + C (17) + C++ (18) + Java (18) + R (17) · Programming Logic Foundation · 7 introductory previews.</div>
    <button className="academy-logic-entry" type="button" onClick={()=>{setInitialAssessmentId(null);setShowAssessments(true);}}><span className="academy-logic-sigma" aria-hidden="true">✓</span><span><strong>Assessment Center</strong><small>Offline quizzes and chapter tests for Logic, Python, C, C++, Java and R · six final exams · saved results</small></span><span aria-hidden="true">↗</span></button>
    {!selectedCourse && <button className="academy-logic-entry" type="button" onClick={()=>{bridge?.postMessage({type:'recordLearningVisit',courseId:'logic',itemId:'logic',visitKind:'course'});setShowLogic(true);}}><span className="academy-logic-sigma" aria-hidden="true">Σ</span><span><strong>Programming Logic Foundation</strong><small>12 reviewed chapters · pseudocode · flowcharts · practice · Explain This</small></span><span aria-hidden="true">↗</span></button>}
    {error && <div className="academy-error" role="alert">{error} <button onClick={()=>{setError('');bridge?.postMessage({type:'getCourses'});}}>Retry catalog</button></div>}
    {loading && <div className="academy-loading" role="status">{loading}</div>}
    {!bridge && <p className="academy-error">Open the dashboard from the VS Code extension to access the local course service.</p>}
    {!selectedCourse && <div className="academy-grid" aria-label="Available course previews">
      {courses.map(c=><button key={c.id} className="academy-card" onClick={()=>chooseCourse(c.id)}>
        <TrackIcon id={c.id}/><span className="academy-card-category">{c.category}</span>
        <strong>{c.name}</strong><span>{(c.id==='python'||c.id==='c'||c.id==='cpp'||c.id==='java'||c.id==='r')?`${c.total_chapters} reviewed chapters · complete learning track`:`${c.total_chapters} planned chapters · ${c.lesson_count_available} reviewed introduction`}</span>
        <span className="academy-card-link">{(c.id==='python'||c.id==='c'||c.id==='cpp'||c.id==='java'||c.id==='r')?`Open complete ${c.name} course ↗`:'View chapter roadmap ↗'}</span>
      </button>)}
    </div>}
    {selectedCourse && <>
      <button className="academy-back" onClick={()=>{selectedCourseRef.current=null;selectedLessonRef.current=null;setSelectedCourse(null);setCourse(null);setLesson(null);setError('');}}>← All courses</button>
      <div className="academy-course-head"><TrackIcon id={selectedCourse}/><div><span className="academy-card-category">{thisCourse?.category}</span><h2>{thisCourse?.name} course</h2><p>{thisCourse?.description}</p></div></div>
      {selectedCourse === 'python' && onOpenLegacyPython && <section className="academy-legacy-bridge" aria-label="Existing Python fundamentals">
        <div><strong>Your saved Python fundamentals</strong><p>The original three introductory Python lessons remain available, with their existing completion progress. They are separate from this course's new introductory preview.</p></div>
        <button type="button" onClick={onOpenLegacyPython}>Continue saved lessons ↗</button>
      </section>}
      {course && <div className="academy-course-layout">
        <nav className="academy-chapters" aria-label="Chapter navigation"><h3>Chapter roadmap</h3><p>{course.total_chapters} planned chapters · chapter 1 has one reviewed introduction</p>
          {course.chapters.map(ch=><div key={ch.id} className="academy-chapter">
            <span className="academy-chapter-title"><b>{String(ch.sequence).padStart(2,'0')}</b> {ch.title}</span>
            {ch.lesson_ids.length ? ch.lesson_ids.map(id=><button key={id} className="academy-open-lesson" onClick={()=>openLesson(id)} aria-current={lesson?.id===id?'page':undefined}>{introductoryLessonLabel(completedIds.includes(id))}</button>) : <small>Planned · not yet available</small>}
          </div>)}
        </nav>
        <div className="academy-lesson-panel">
          {!lesson && <div className="academy-lesson-placeholder"><h3>Begin with the introductory lesson</h3><p>Choose <strong>Open introductory lesson</strong> in chapter 1. This is a reviewed starting lesson, not a complete chapter. Full lessons for the remaining chapters will arrive in later approved milestones.</p></div>}
          {lesson && <article onMouseUp={getSelection} className="academy-lesson" aria-label="Course lesson preview">
            <div className="academy-label">REVIEWED INTRODUCTION · FULL CHAPTER NOT YET PUBLISHED</div>
            <h2>{lesson.title}</h2><p className="academy-summary">{lesson.summary}</p>
            <h3>Example {lesson.course_id==='statistics'?'formula':'code'}</h3>
            <pre><code>{lesson.code}</code></pre>
            <div className="academy-output"><strong>EXPECTED RESULT</strong><p>{lesson.expected_output}</p></div>
            <h3>Step-by-step explanation</h3><ol>{lesson.explanation.map((step,i)=><li key={i}>{step}</li>)}</ol>
            <h3>Explore individual symbols and terms</h3>
            <p className="academy-help">Select any reviewed item below for its name, meaning and example. You can also highlight matching text from the lesson and choose Explain selection.</p>
            <div className="academy-concepts">{concepts.map(c=><button key={c.term} onClick={()=>explain(c.term)} title={`Explain ${c.name}`}>{c.term} <span>↗</span></button>)}</div>
            {selectedText && <div className="academy-selection"><span>Selected: <strong>{selectedText}</strong></span><button onClick={()=>explain(selectedText)}>Explain selection</button><button onClick={()=>setSelectedText('')} aria-label="Clear selected text">×</button></div>}
            {conceptNotice && <p role="status" className="academy-help">{conceptNotice}</p>}
            {currentConcept && <section className="academy-definition" aria-live="polite"><div className="academy-label">REVIEWED OFFLINE GLOSSARY</div><h4>{currentConcept.term} — {currentConcept.name}</h4><p>{currentConcept.meaning}</p><strong>Example</strong><p>{currentConcept.example}</p></section>}
            <h3>Practice prompt</h3><p>{lesson.exercise}</p>
            <button className="academy-complete" type="button" onClick={()=>{setInitialAssessmentId(`${lesson.course_id}-intro-quiz`);setShowAssessments(true);}}>Take introductory lesson quiz ↗</button>
            <p className="academy-help">This quiz evaluates only the reviewed introduction, not the entire course or chapter.</p>
            <button className="academy-complete" disabled={Boolean(loading)} onClick={()=>{setLoading('Saving course lesson progress…');bridge?.postMessage({type:'setCourseLessonProgress',courseLessonId:lesson.id,completed:!completed});}}>{completed?'✓ Intro lesson completed — undo':'Mark introductory lesson complete'}</button>
            <p className="academy-help">Completing this introduction records only this introductory lesson. It does not count as completion of the full course or chapter.</p>
          </article>}
        </div>
      </div>}
    </>}
  </section>;
}
