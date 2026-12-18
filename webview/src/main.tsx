import { StrictMode, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import MarkdownAnswer from './MarkdownAnswer';
import CourseAcademy from './CourseAcademy';
import { buildQuestionIndex } from './questionNavigator';
import { isLessonComplete, type Bootstrap, type Progress, type Lesson } from './progress';
import LearningProgress, { LearningOverview } from './LearningProgressView';
import { validLearningSummary, type LearningSummary, type LearningVisit } from './learningProgress';
import { resetLearningScroll } from './learningScroll';
import { normalizeTheme, type ThemePreference } from './themePreference';
import './style.css';
import './answer-styles.css';
import './brand-theme.css';

type Page = 'dashboard' | 'ai' | 'courses' | 'learn' | 'progress' | 'roadmap';
type AiMode = 'chat' | 'explain' | 'debug' | 'hint';
type AiDepth = 'quick' | 'balanced' | 'detailed';
type AiDelivery = 'live' | 'reliable';
type AiStatus = { online: boolean; models: string[]; preferred_model: string | null; message: string };
type AiTurn = { role: 'user' | 'assistant'; content: string; mode: AiMode; model?: string };
const aiModes: {value: AiMode; label: string; description: string}[] = [
  { value: 'chat', label: 'Ask Sensei', description: 'Programming questions and conceptual guidance' },
  { value: 'explain', label: 'Explain Code', description: 'Understand pasted or selected code line by line' },
  { value: 'debug', label: 'Find Possible Bugs', description: 'Identify likely problems and suggest corrections' },
  { value: 'hint', label: 'Progressive Hints', description: 'Get a nudge before the complete solution' },
];
type VsCodeApi = { postMessage(message: object): void; getState?(): Record<string, unknown> | undefined; setState?(state: Record<string, unknown>): void };

declare global {
  interface Window { acquireVsCodeApi?: () => VsCodeApi }
}
const vsCode = window.acquireVsCodeApi?.();
const initialTheme = normalizeTheme(vsCode?.getState?.()?.themePreference);

const navIcons: Record<Page, string> = {
  dashboard: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  courses: 'M4 5h7v15H4z M13 5h7v15h-7z',
  ai: 'm12 2 1.9 6.1L20 10l-6.1 1.9L12 18l-1.9-6.1L4 10l6.1-1.9L12 2z M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z',
  learn: 'M4 4.5C7.2 3 10 4 12 5.5c2-1.5 4.8-2.5 8-1v14c-3.2-1.4-6-0.5-8 1-2-1.5-4.8-2.4-8-1v-14z M12 5.5v14',
  progress: 'M4 18v-5 M10 18V6 M16 18V10 M22 18V3 M2 21h21',
  roadmap: 'M6 4a2 2 0 1 0 0 4 2 2 0 0 0 0-4z M18 16a2 2 0 1 0 0 4 2 2 0 0 0 0-4z M7.5 8v4c0 2 2 3 4 3h3c2 0 3 1 3 2',
};
function NavIcon({ name }: {name: Page}) {
  return <svg className="nav-glyph" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"><path d={navIcons[name]}/></svg>;
}


const planned = [
  { icon: '{ }', title: 'Advanced Code Analysis', desc: 'Deeper project-wide diagnostics, refactoring and testing tools.', phase: 'Phase 3' },
  { icon: '⌘', title: 'Complete Language Courses', desc: 'Twelve foundation-to-advanced learning tracks — content rollout after 3.1.', phase: 'Phases 3.4–3.15' },
  { icon: '↗', title: 'Advanced Mentoring', desc: 'Personalized revision and code optimization.', phase: 'Phase 9' }
];

function App() {
  const [page, setPage] = useState<Page>('dashboard');
  const [themePreference, setThemePreference] = useState<ThemePreference>(initialTheme);
  const themeSetByUser = useRef(false);
  const [data, setData] = useState<Bootstrap | null>(null);
  const [progress, setProgress] = useState<Progress | null>(null);
  const [learningSummary, setLearningSummary] = useState<LearningSummary | null>(null);
  const [learningError, setLearningError] = useState('');
  const [resumeTarget, setResumeTarget] = useState<LearningVisit | null>(null);
  const [selected, setSelected] = useState('python-hello');
  const [pending, setPending] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [aiStatus, setAiStatus] = useState<AiStatus | null>(null);
  const [aiError, setAiError] = useState('');
  const [aiModel, setAiModel] = useState('');
  const [aiMode, setAiMode] = useState<AiMode>('chat');
  const [aiPrompt, setAiPrompt] = useState('');
  const [aiCode, setAiCode] = useState('');
  const [aiLanguage, setAiLanguage] = useState('');
  const [aiBusy, setAiBusy] = useState(false);
  const [aiDepth, setAiDepth] = useState<AiDepth>('balanced');
  const [aiDelivery, setAiDelivery] = useState<AiDelivery>('live');
  const startedAt = useRef<number | null>(null);
  const [deliveryNotice, setDeliveryNotice] = useState('');
  const fallbackUsed = useRef(false);
  const [streamPreview, setStreamPreview] = useState('');
  const streamTextRef = useRef('');
  const [warmupNotice, setWarmupNotice] = useState('');
  const warmupSent = useRef(new Set<string>());
  const currentModel = useRef('');
  const [aiTurns, setAiTurns] = useState<AiTurn[]>([]);
  const pendingAi = useRef<{ id: string; turn: AiTurn; delivery: AiDelivery } | null>(null);
  const requestCounter = useRef(0);
  const conversationListRef = useRef<HTMLDivElement>(null);
  const [previewQuestion, setPreviewQuestion] = useState('');
  const [activeQuestionIndex, setActiveQuestionIndex] = useState<number | null>(null);
  const questionIndex = buildQuestionIndex(aiTurns);
  currentModel.current = aiModel;

  function selectTheme(preference: ThemePreference) {
    themeSetByUser.current = true;
    setThemePreference(preference);
    vsCode?.postMessage({ type: 'setThemePreference', theme: preference });
  }

  useEffect(() => {
    document.documentElement.dataset.senseiTheme = themePreference;
    // Webview state makes reloads look consistent while extension.globalState
    // provides reliable persistence across restarts and open dashboard views.
    vsCode?.setState?.({ ...(vsCode.getState?.() ?? {}), themePreference });
  }, [themePreference]);

  useEffect(() => {
    if (page !== 'ai' || !aiStatus?.online || !aiModel || warmupSent.current.has(aiModel)) return;
    warmupSent.current.add(aiModel);
    setWarmupNotice('Preparing selected model in the background while you type…');
    vsCode?.postMessage({ type: 'aiWarmup', model: aiModel });
  }, [page, aiStatus?.online, aiModel]);

  function jumpToQuestion(index: number) {
    const list = conversationListRef.current;
    const target = list?.querySelector<HTMLElement>(`[data-ai-question-index="${index}"]`);
    if (!list || !target) return;
    const top = target.getBoundingClientRect().top - list.getBoundingClientRect().top + list.scrollTop - 12;
    list.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
    setActiveQuestionIndex(index);
  }

  function refreshModels() {
    setAiError('');
    vsCode?.postMessage({ type: 'aiStatus' });
  }

  function sendToSensei() {
    if (pendingAi.current || !aiStatus?.online || !aiModel) return;
    const prompt = aiPrompt.trim();
    const code = aiCode.trim();
    if (!prompt && !code) { setAiError('Enter a question or code first.'); return; }
    if ((aiMode === 'explain' || aiMode === 'debug') && !code) {
      setAiError('Paste or select code for Explain/Debug modes.'); return;
    }
    const id = `ai-${++requestCounter.current}`;
    const turn: AiTurn = { role: 'user', content: code ? `${prompt || aiMode}\n\n${code}` : prompt, mode: aiMode };
    pendingAi.current = { id, turn, delivery: aiDelivery };
    setAiBusy(true);
    startedAt.current = Date.now();
    streamTextRef.current = '';
    setStreamPreview('');
    setAiError('');
    setDeliveryNotice('');
    fallbackUsed.current = false;
    const history = aiMode === 'chat' ? aiTurns.slice(-8).map(t => ({role: t.role, content: t.content.slice(0, 3000)})) : [];
    vsCode?.postMessage({ type: aiDelivery === 'live' ? 'aiChatStream' : 'aiChat', requestId: id,
      payload: { model: aiModel, mode: aiMode, prompt, code, language: aiLanguage.trim(), history, depth: aiDepth } });
  }

  function reload() {
    setError('');
    vsCode?.postMessage({ type: 'bootstrap' });
    vsCode?.postMessage({ type: 'getLearningSummary' });
  }

  useEffect(() => {
    function handler(event: MessageEvent) {
      const message = event.data;
      if (!message || typeof message !== 'object') return;
      if (message.type === 'themePreference') {
        if (message.broadcast === true || !themeSetByUser.current) setThemePreference(normalizeTheme(message.theme));
      } else if (message.type === 'bootstrap') {
        const bootstrap = message.data as Bootstrap;
        setData(bootstrap);
        setProgress(bootstrap.progress);
        setError('');
        setPending(null);
      } else if (message.type === 'learningSummary') {
        if (validLearningSummary(message.data as LearningSummary)) {
          setLearningSummary(message.data as LearningSummary);
          setLearningError('');
        } else setLearningError('Learning progress data did not match the expected published course inventory.');
      } else if (message.type === 'learningError') {
        setLearningError(String(message.message || 'Could not load the saved learning summary.'));
      } else if (message.type === 'progress') {
        const payload = message.data as { progress: Progress };
        setProgress(payload.progress);
        setPending(null);
        setError('');
      } else if (message.type === 'aiStatus') {
        const status = message.data as AiStatus;
        setAiStatus(status);
        setAiModel(previous => status.models.includes(previous) ? previous : (status.preferred_model ?? ''));
        if (status.online) setAiError('');
      } else if (message.type === 'aiWarmup') {
        const data = message.data as { model?: string; state?: string };
        if (data.model === currentModel.current && data.state === 'ready') {
          setWarmupNotice('Selected model is prepared for faster follow-up answers.');
        }
      } else if (message.type === 'aiWarmupError') {
        setWarmupNotice('Automatic model preparation was unavailable; you can still use Ask Sensei.');
      } else if (message.type === 'aiChunk') {
        if (!pendingAi.current || pendingAi.current.id !== message.requestId) return;
        if (typeof message.text !== 'string') return;
        streamTextRef.current += message.text;
        setStreamPreview(streamTextRef.current);
      } else if (message.type === 'aiStreamRetry') {
        if (!pendingAi.current || pendingAi.current.id !== message.requestId) return;
        fallbackUsed.current = true;
        streamTextRef.current = '';
        setStreamPreview('');
        setDeliveryNotice('Live stream interrupted. Recovering with reliable response mode…');
      } else if (message.type === 'aiResponse') {
        const request = pendingAi.current;
        if (!request || request.id !== message.requestId) return;
        const data = message.data as { reply: string; model: string; mode: AiMode };
        pendingAi.current = null;
        streamTextRef.current = '';
        setStreamPreview('');
        setAiTurns(previous => [...previous, request.turn,
          { role: 'assistant', content: data.reply, model: data.model, mode: data.mode }]);
        setAiBusy(false);
        const duration = startedAt.current === null ? null : Math.max(0, (Date.now() - startedAt.current) / 1000);
        startedAt.current = null;
        const timing = duration === null ? '' : ` (${duration.toFixed(1)}s on this device)`;
        if (fallbackUsed.current) setDeliveryNotice(`Answer delivered using reliable fallback${timing}.`);
        else if (data.reply && request.delivery === 'reliable') setDeliveryNotice(`Reliable answer complete${timing}. Non-streaming shows text only after generation.`);
        setAiPrompt('');
      } else if (message.type === 'aiError') {
        if (message.requestId && message.requestId !== pendingAi.current?.id) return;
        const request = pendingAi.current;
        if (request && streamTextRef.current.trim()) {
          const partial = streamTextRef.current.trim() + '\n\n*This reply was interrupted before completion.*';
          setAiTurns(previous => [...previous, request.turn,
            { role: 'assistant', content: partial, model: 'Interrupted local response', mode: request.turn.mode }]);
        }
        pendingAi.current = null;
        streamTextRef.current = '';
        setStreamPreview('');
        setAiBusy(false);
        startedAt.current = null;
        setDeliveryNotice('');
        setAiError(String(message.message || 'The local AI request failed.'));
      } else if (message.type === 'editorSelection') {
        const selection = message.data as { code?: string; language?: string };
        if (typeof selection.code === 'string') {
          setAiCode(selection.code);
          setAiLanguage(typeof selection.language === 'string' ? selection.language : '');
          setAiMode('explain');
          setPage('ai');
          setAiError('');
        }
      } else if (message.type === 'error') {
        setPending(null);
        setError(String(message.message || 'Unknown backend error'));
      }
    }
    window.addEventListener('message', handler);
    vsCode?.postMessage({ type: 'getThemePreference' });
    vsCode?.postMessage({ type: 'bootstrap' });
    vsCode?.postMessage({ type: 'getLearningSummary' });
    vsCode?.postMessage({ type: 'aiStatus' });
    return () => window.removeEventListener('message', handler);
  }, []);

  function toggle(lesson: Lesson) {
    if (!progress || pending) return;
    setPending(lesson.id);
    const completed = !isLessonComplete(progress, lesson.id);
    vsCode?.postMessage({ type: 'updateProgress', lessonId: lesson.id, completed });
  }

  const currentLesson = data?.lessons.find(item => item.id === selected) ?? data?.lessons[0];
  function showLearning(visit?: LearningVisit) {
    if (visit?.kind === 'legacy') { setSelected(visit.item_id); setPage('learn'); return; }
    setResumeTarget(visit ?? null);
    setPage('courses');
  }
  useEffect(() => {
    resetLearningScroll();
    if (page === 'dashboard' || page === 'progress') vsCode?.postMessage({ type: 'getLearningSummary' });
  }, [page]);


  return <div className="shell">
    <header className="topbar">
      <div className="brand"><span className="mark"><span className="ss-logo-art" aria-hidden="true" /></span><div><strong>Syntax<span className="brand-dash">-</span>Sensei</strong><small>YOUR OFFLINE CODING STUDIO</small></div></div>
      <div className="topbar-actions">
        <div className="theme-picker" role="group" aria-label="Appearance mode">
          {(['dark', 'light', 'system'] as const).map(value => <button key={value} type="button" className={themePreference === value ? 'selected' : ''} aria-pressed={themePreference === value} title={`${value[0].toUpperCase() + value.slice(1)} appearance`} onClick={() => selectTheme(value)}>{value === 'dark' ? '☾' : value === 'light' ? '☀' : '◐'}<span>{value === 'dark' ? 'Dark' : value === 'light' ? 'Light' : 'System'}</span></button>)}
        </div>
        <span className="phase-chip">PHASE 03.5 · COMPLETE PYTHON + C</span>
      </div>
    </header>
    <div className="workspace">
      <aside className="sidebar">
        <p className="section-label">WORKSPACE</p>
        <nav aria-label="Syntax-Sensei navigation">
          <button className={page === 'dashboard' ? 'active' : ''} aria-current={page === 'dashboard' ? 'page' : undefined} onClick={() => setPage('dashboard')}><span className="nav-icon"><NavIcon name="dashboard" /></span> Overview</button>
          <button className={page === 'ai' ? 'active' : ''} aria-current={page === 'ai' ? 'page' : undefined} onClick={() => setPage('ai')}><span className="nav-icon"><NavIcon name="ai" /></span> AI Sensei</button>
          <button className={page === 'courses' || page === 'learn' ? 'active' : ''} aria-current={page === 'courses' || page === 'learn' ? 'page' : undefined} onClick={() => setPage('courses')}><span className="nav-icon"><NavIcon name="courses" /></span> Course Academy</button>
          <button className={page === 'progress' ? 'active' : ''} aria-current={page === 'progress' ? 'page' : undefined} onClick={() => setPage('progress')}><span className="nav-icon"><NavIcon name="progress" /></span> My Progress</button>
          <button className={page === 'roadmap' ? 'active' : ''} aria-current={page === 'roadmap' ? 'page' : undefined} onClick={() => setPage('roadmap')}><span className="nav-icon"><NavIcon name="roadmap" /></span> Roadmap</button>
        </nav>
        <div className="sidebar-footer"><div className="sidebar-status"><span className="signal"/> Local Engine <b>READY</b></div><small>FastAPI · Ollama · SQLite</small><div className="sidebar-signature">&lt; build · learn · repeat /&gt;</div></div>
      </aside>
      <main className="main">
        {error && <section className="error" role="alert"><strong>Connection or save error</strong><p>{error}</p><p>Check VS Code → View → Output → Syntax-Sensei.</p><button onClick={reload}>Retry connection</button></section>}
        {!data ? <section className="loading"><div className="spinner"></div><h2>Starting your workspace</h2><p>{vsCode ? 'Connecting to the local Python service...' : 'Open this page inside the VS Code extension.'}</p><button onClick={reload}>Retry</button></section> : <>
          {page === 'dashboard' && <>
            <div className="dashboard-intro"><div className="eyebrow">// YOUR DEVELOPER HEADQUARTERS</div><div className="dash-version">STATUS: LOCAL · OFFLINE-FIRST</div></div>
            <h1 className="dashboard-title">Code your next <span>breakthrough.</span></h1>
            <p className="lead">A focused studio for curious developers. Explore lessons, investigate code, and learn with your private, local AI mentor.</p>
            <div className="hero-panel studio-hero">
              <div className="hero-copy"><div className="hero-badge"><span className="signal" /> SYSTEM READY <span className="hero-badge-right">// v0.2.1</span></div>
                <span className="kicker">MEET YOUR AI COPILOT</span><h2>Turn curiosity<br/><span>into clean code.</span></h2>
                <p>Ask a question, trace an algorithm, or troubleshoot bugs with an AI tutor running right on your machine.</p>
                <div className="hero-actions"><button className="primary" onClick={() => setPage('ai')}>Launch AI Sensei <span>↗</span></button><button className="secondary" onClick={() => setPage('courses')}>Browse all courses</button></div>
                <div className="hero-tags"><span>01 // LEARN</span><span>02 // EXPLAIN</span><span>03 // DEBUG</span></div>
              </div>
              <div className="hero-visual" aria-hidden="true"><div className="hero-glow"/><span className="ss-hero-mark ss-logo-art"/><div className="big-code"><div className="code-window-top"><i/><i/><i/><span>mentor.py</span></div><span className="line-no">01</span> <span className="violet">def</span> learn():<br/><span className="line-no">02</span> &nbsp; <span className="green">return</span> <span className="yellow">"level_up()"</span><br/><span className="line-no">03</span> <span className="violet">print</span>(learn())</div></div>
            </div>
            {learningError && <div className="error" role="alert">{learningError} <button onClick={()=>vsCode?.postMessage({type:'getLearningSummary'})}>Retry tracker</button></div>}
            <LearningOverview summary={learningSummary} onOpenLearning={showLearning} onOpenProgress={()=>setPage('progress')} />
            <div className="section-heading"><h2>Build your momentum</h2><span>Choose what to explore next</span></div>
            <div className="quick-actions"><button onClick={() => setPage('ai')}><span>⌘</span><strong>Ask the mentor</strong><small>Explain, debug or get a hint</small><b>↗</b></button><button onClick={() => setPage('courses')}><span>&lt;/&gt;</span><strong>Explore Course Academy</strong><small>12 tracks and the logic foundation</small><b>↗</b></button></div>
            <div className="section-heading"><h2>Learning Academy</h2><span>Python + C + C++ + Java + R + Logic · offline learning</span></div>
            <div className="quick-actions"><button onClick={() => setPage('courses')}><span>⌘</span><strong>Browse all 12 tracks</strong><small>Complete Python, C, C++, Java and R courses, logic and other previews</small><b>↗</b></button></div>
            <div className="section-heading upcoming-heading"><h2>On the roadmap</h2><span>Planned features — not available yet</span></div>
            <div className="features">{planned.slice(0,4).map(f => <div className="feature" key={f.title}><div className="feature-icon">{f.icon}</div><strong>{f.title}</strong><p>{f.desc}</p><small>{f.phase} · Planned</small></div>)}</div>
          </>}
          {page === 'ai' && <>
            <div className="eyebrow">LOCAL AI CODING MENTOR</div>
            <h1>Ask Syntax-Sensei<span className="dot">.</span></h1>
            <p className="lead">Chat about programming, explain your code, investigate possible bugs, or ask for a hint. Your prompts go only to the Ollama service running on this computer.</p>
            <section className="ai-statusbar" aria-label="Ollama status">
              <div><span className={aiStatus?.online ? 'ai-dot ai-connected' : 'ai-dot'}></span><strong>{!aiStatus ? 'Checking Ollama...' : aiStatus.online ? 'Ollama connected locally' : 'Ollama disconnected'}</strong><small>{aiStatus?.message ?? 'Reading installed models from 127.0.0.1:11434...'}</small></div>
              <button className="secondary ai-refresh" onClick={refreshModels}>↻ Refresh models</button>
            </section>
            {warmupNotice && <p className="ai-warmup-note" role="status">{warmupNotice}</p>}
            <div className="ai-panel">
              <div className="ai-form">
                <div className="ai-input-row">
                  <label className="ai-label">Installed model<select aria-label="Installed Ollama model" value={aiModel} onChange={e => setAiModel(e.target.value)} disabled={aiBusy || !aiStatus?.online || !aiStatus.models.length}><option value="">{aiStatus?.models.length ? 'Choose a model' : 'No local models available'}</option>{(aiStatus?.models ?? []).map(m => <option key={m} value={m}>{m}</option>)}</select></label>
                  <label className="ai-label">Mode<select aria-label="AI assistance mode" value={aiMode} onChange={e => setAiMode(e.target.value as AiMode)} disabled={aiBusy}>{aiModes.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}</select></label>
                </div>
                <label className="ai-label ai-depth-label" htmlFor="ai-depth">Answer depth
                  <select id="ai-depth" value={aiDepth} disabled={aiBusy} onChange={e => setAiDepth(e.target.value as AiDepth)}>
                    <option value="quick">Quick — shorter, code example included</option>
                    <option value="balanced">Balanced — recommended</option>
                    <option value="detailed">Detailed — comprehensive, slower</option>
                  </select>
                </label>
                <label className="ai-label ai-delivery-label">Response delivery
                  <select aria-label="AI response delivery" value={aiDelivery} disabled={aiBusy} onChange={e => setAiDelivery(e.target.value as AiDelivery)}>
                    <option value="live">Live — streaming with automatic recovery</option>
                    <option value="reliable">Reliable — complete answer, no streaming</option>
                  </select>
                </label>
                <div className="speed-preset-row">
                  <button type="button" className="speed-preset" disabled={aiBusy}
                    onClick={() => { setAiDelivery('reliable'); setAiDepth('quick'); setDeliveryNotice('Fast Reliable preset enabled: shorter reply and smaller context. You can change Answer depth any time.'); }}>
                    Fast Reliable preset
                  </button>
                  <span className="speed-preset-note">Uses Quick depth to reduce generation work. For earlier visible text, use Live mode.</span>
                </div>
                {aiDelivery === 'reliable' && <p className="ai-reliable-tip">Reliable waits until the complete answer is ready. Detailed answers take longer on 8 GB RAM; switch to Quick or the fast preset for short questions.</p>}
                <p className="ai-mode-help">{aiModes.find(m => m.value === aiMode)?.description}</p>
                {deliveryNotice && <div className="ai-delivery-notice" role="status">{deliveryNotice}</div>}
                <label className="ai-label" htmlFor="ai-question">Your question</label>
                <textarea id="ai-question" className="ai-textarea" maxLength={5000} rows={3} value={aiPrompt} onChange={e => setAiPrompt(e.target.value)} disabled={aiBusy} placeholder={aiMode === 'chat' ? 'How do Python functions work?' : aiMode === 'hint' ? 'I am stuck writing a sorting algorithm...' : 'Explain what I should understand about this code...'} />
                <div className="ai-code-title"><label className="ai-label" htmlFor="ai-code">Code (optional for Chat/Hints)</label><small>Or select code in the editor and run “Syntax-Sensei: Explain Selected Code”</small></div>
                <textarea id="ai-code" className="ai-textarea ai-code" maxLength={12000} rows={6} value={aiCode} onChange={e => setAiCode(e.target.value)} disabled={aiBusy} placeholder="Paste a small code sample here..." spellCheck={false}/>
                <label className="ai-label ai-language" htmlFor="ai-language">Programming language (optional)<input id="ai-language" maxLength={60} value={aiLanguage} onChange={e => setAiLanguage(e.target.value)} disabled={aiBusy} placeholder="Python, Java, C++, R..." /></label>
                {aiError && <div className="ai-error" role="alert"><strong>AI request issue</strong><p>{aiError}</p></div>}
                <div className="ai-actions"><button className="primary" disabled={aiBusy || !aiStatus?.online || !aiModel} onClick={sendToSensei}>{aiBusy ? 'Thinking locally...' : 'Ask Sensei →'}</button><button className="secondary" disabled={aiBusy || !aiTurns.length} onClick={() => { setAiTurns([]); setPreviewQuestion(''); setActiveQuestionIndex(null); }}>Clear chat</button></div>
                <p className="ai-note">Review selected code before sending. Do not include passwords or secrets. No files are read automatically. AI answers can be wrong; code is not executed. Answers appear progressively as the local model generates them. Quick mode can finish sooner; detailed mode uses more tokens. First loading can still take time on an 8 GB PC.</p>
              </div>
              <div className="ai-conversation">
                <div className="ai-convo-head"><strong>Conversation</strong><small>Session only · Questions at right</small></div>
                {questionIndex.length > 0 && <div className="ai-jump-preview" title={previewQuestion || 'Hover over a question line to preview it'}>
                  {previewQuestion || `Question map · ${questionIndex.length} question${questionIndex.length === 1 ? '' : 's'} · hover a line, click to jump`}
                </div>}
                <div className="ai-message-split">
                  <div className="ai-message-list" ref={conversationListRef} aria-label="AI conversation" aria-live="polite">
                    {!aiTurns.length && <div className="ai-empty"><span className="ss-empty-icon ss-logo-art" aria-hidden="true"/><h3>Your coding mentor is ready.</h3><p>Select a local model, choose a mode and ask your first question. No cloud account or API key is needed.</p></div>}
                    {aiTurns.map((turn, index) => <article className={`ai-turn ${turn.role}`} data-ai-question-index={turn.role === 'user' ? index : undefined} key={index}><div className="ai-turn-top"><strong>{turn.role === 'user' ? 'You' : 'Syntax-Sensei'}</strong><small>{turn.role === 'user' ? aiModes.find(m => m.value === turn.mode)?.label : turn.model}</small></div>{turn.role === 'assistant' ? <MarkdownAnswer content={turn.content} /> : <div className="ai-user-text">{turn.content}</div>}</article>)}
                    {aiBusy && <article className="ai-turn assistant ai-streaming" aria-label="AI response in progress">
                      <div className="ai-turn-top"><strong>Syntax-Sensei</strong><small>{aiDelivery === 'live' ? 'Responding live' : 'Preparing complete answer'} · {aiDepth}</small></div>
                      {streamPreview ? <MarkdownAnswer content={streamPreview} /> : <div className="ai-pending"><div className="spinner"></div> {aiDelivery === 'live' ? 'Preparing the first words locally…' : 'Preparing the complete answer locally…'}</div>}
                      <div className="ai-streaming-footer"><span className="ai-streaming-dot" /> Generating locally — response is not complete</div>
                    </article>}
                  </div>
                  {questionIndex.length > 0 && <nav className="ai-question-map" aria-label="Jump to earlier questions">
                    <span className="ai-map-caption" aria-hidden="true">Q</span>
                    {questionIndex.map(entry => <button key={entry.turnIndex} type="button"
                      className={`ai-map-tick ${activeQuestionIndex === entry.turnIndex ? 'active' : ''}`}
                      aria-label={`Jump to question ${entry.number}: ${entry.preview}`}
                      aria-current={activeQuestionIndex === entry.turnIndex ? 'location' : undefined}
                      title={`Question ${entry.number}: ${entry.preview}`}
                      onMouseEnter={() => setPreviewQuestion(`Q${entry.number} · ${entry.preview}`)}
                      onMouseLeave={() => setPreviewQuestion('')}
                      onFocus={() => setPreviewQuestion(`Q${entry.number} · ${entry.preview}`)}
                      onBlur={() => setPreviewQuestion('')}
                      onClick={() => jumpToQuestion(entry.turnIndex)}>
                        <span className="ai-map-line" aria-hidden="true" />
                      </button>)}
                  </nav>}
                </div>
              </div>
            </div>
          </>}
          {page === 'courses' && <CourseAcademy bridge={vsCode} onOpenLegacyPython={() => setPage('learn')} initialResume={resumeTarget} />}
          {page === 'learn' && <>
            <button className="secondary" type="button" onClick={() => setPage('courses')}>← All courses</button><div className="eyebrow">EARLIER PYTHON FUNDAMENTALS · SAVED PROGRESS</div><h1>Small steps. Real progress<span className="dot">.</span></h1>
            <p className="lead">These three introductory lessons demonstrate the lesson viewer and persistent completion tracking. Complete Python, C and C++ courses, Programming Logic and offline quizzes are available from Course Academy.</p>
            <div className="lesson-layout">
              <div className="lesson-picker"><div className="section-label">PREVIEW LESSONS</div>{data.lessons.map((lesson, index) => <button key={lesson.id} className={selected === lesson.id ? 'picked' : ''} onClick={() => { setSelected(lesson.id); vsCode?.postMessage({type:'recordLearningVisit',courseId:'python',itemId:lesson.id,visitKind:'legacy'}); }}><span className="lesson-index">{String(index+1).padStart(2,'0')}</span><span><strong>{lesson.title}</strong><small>{lesson.duration_minutes} min · {lesson.level}</small></span>{progress && isLessonComplete(progress,lesson.id) ? <span className="completed-symbol">✓</span> : null}</button>)}</div>
              {currentLesson && <article className="lesson-card"><div className="lesson-meta">{currentLesson.language} · {currentLesson.level} · {currentLesson.duration_minutes} min</div><h2>{currentLesson.title}</h2><p className="lesson-desc">{currentLesson.description}</p><div className="code-label">EXAMPLE CODE</div><pre><code>{currentLesson.code}</code></pre><h3>Step-by-step explanation</h3><ol>{currentLesson.explanation.map((step, i) => <li key={i}>{step}</li>)}</ol><div className="output"><span>EXPECTED OUTPUT</span><code>{currentLesson.expected_output}</code></div><button className="primary" disabled={pending !== null} onClick={() => toggle(currentLesson)}>{pending === currentLesson.id ? 'Saving...' : progress && isLessonComplete(progress, currentLesson.id) ? '✓ Completed — click to undo' : 'Mark lesson complete'}</button></article>}
            </div>
          </>}
          {page === 'progress' && <>
            {learningError && <div className="error" role="alert">{learningError} <button onClick={()=>vsCode?.postMessage({type:'getLearningSummary'})}>Retry tracker</button></div>}
            <LearningProgress summary={learningSummary} onRefresh={()=>vsCode?.postMessage({type:'getLearningSummary'})}
              onOpenLearning={showLearning} onOpenLegacy={()=>setPage('learn')}/>
          </>}
          {page === 'roadmap' && <><div className="eyebrow">OUR DEVELOPMENT JOURNEY</div><h1>Built carefully, phase by phase<span className="dot">.</span></h1><p className="lead">Features are clearly labeled by delivery status so you always know what actually works.</p><div className="roadmap-list"><div className="roadmap-item ready"><span>01</span><div><strong>Extension + API + SQLite</strong><p>Development foundation, learning preview, progress persistence</p></div><b>PHASE 1 · DONE</b></div><div className="roadmap-item ready"><span>02</span><div><strong>Offline Ollama AI Integration</strong><p>Local AI chat, model switching, code explanations, debugging hints</p></div><b>THIS PHASE</b></div>{planned.map((f,i)=><div className="roadmap-item" key={f.title}><span>{String(i+3).padStart(2,'0')}</span><div><strong>{f.title}</strong><p>{f.desc}</p></div><b>PLANNED</b></div>)}</div></>}
        </>}
        <footer className="footer"><span>SYNTAX-SENSEI / PHASE 3.5</span><span>Ollama local-only · AI chat not saved to SQLite</span></footer>
      </main>
    </div>
  </div>;
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>);
