import * as React from 'react';
import type { LearningSummary, LearningVisit } from './learningProgress';
import { relativeTime, safePercent } from './learningProgress';
import './learning-progress.css';

export function LearningOverview({ summary, onOpenLearning, onOpenProgress }: {
  summary: LearningSummary | null;
  onOpenLearning: (visit?: LearningVisit) => void;
  onOpenProgress: () => void;
}) {
  return <>
    <div className="stat-grid learning-overview-stats" aria-label="All-course learning overview">
      <div className="stat"><span>CHAPTERS STUDIED</span><strong>{summary ? summary.chapters_studied : '—'}<em> / {summary?.chapters_available ?? 100}</em></strong><small>Python + C + C++ + Java + R + Programming Logic · published full chapters</small></div>
      <div className="stat"><span>CHAPTERS MASTERED</span><strong>{summary?.chapters_mastered ?? '—'}</strong><small>Studied and chapter test passed</small></div>
      <div className="stat"><span>ASSESSMENT ATTEMPTS</span><strong>{summary?.submitted_attempts ?? '—'}</strong><small>{summary?.assessments_passed ?? '—'} distinct assessments passed</small></div>
    </div>
    <section className="learning-resume" aria-label="Resume your learning">
      <div><span className="academy-label">CONTINUE YOUR LEARNING JOURNEY</span>
        <h2>{summary?.last_visited ? summary.last_visited.title : 'Choose your first course'}</h2>
        <p>{summary?.last_visited ? `${summary.last_visited.course_id.toUpperCase()} · ${summary.last_visited.kind} · last opened ${relativeTime(summary.last_visited.visited_at)}` : 'Your most recently opened chapter or lesson will appear here as you study.'}</p>
      </div>
      <div className="learning-resume-buttons"><button type="button" onClick={() => onOpenLearning(summary?.last_visited ?? undefined)}>{summary?.last_visited?.kind==='assessment'?'Open Assessment Center ↗':'Continue learning ↗'}</button><button type="button" onClick={onOpenProgress}>View all progress</button></div>
    </section>
  </>;
}

export default function LearningProgress({ summary, onRefresh, onOpenLearning, onOpenLegacy }: {
  summary: LearningSummary | null;
  onRefresh: () => void;
  onOpenLearning: (visit?: LearningVisit) => void;
  onOpenLegacy: () => void;
}) {
  return <section className="learning-dashboard" aria-label="Live learning progress across all courses">
    <div className="eyebrow">YOUR LEARNING JOURNEY · SAVED LOCALLY</div>
    <h1>Track your <span>real progress.</span></h1>
    <p className="lead">Updated whenever you study, open a chapter, or submit an assessment. Progress comes from your local SQLite records, not simulated activity or time spent.</p>
    <div className="learning-head-actions"><button type="button" className="secondary" onClick={onRefresh}>↻ Refresh saved progress</button></div>
    {!summary ? <div role="status" className="progress-card">Loading saved progress from your local backend…</div> : <>
      <div className="learning-stats">
        <div><span>FULL CHAPTERS STUDIED</span><strong>{summary.chapters_studied}/{summary.chapters_available}</strong></div>
        <div><span>CHAPTERS MASTERED</span><strong>{summary.chapters_mastered}</strong></div>
        <div><span>ASSESSMENT ATTEMPTS</span><strong>{summary.submitted_attempts}</strong></div>
        <div><span>ASSESSMENTS PASSED</span><strong>{summary.assessments_passed}</strong></div>
      </div>
      <div className="progress-card" aria-label="Published chapter learning progress">
        <div className="progress-top"><div><span>PUBLISHED FULL CHAPTERS · PYTHON + C + C++ + JAVA + LOGIC</span><h2>{safePercent(summary.chapters_studied,summary.chapters_available)}% studied</h2></div><strong>{summary.chapters_studied}/{summary.chapters_available}</strong></div>
        <div className="meter large"><div style={{width:`${safePercent(summary.chapters_studied,summary.chapters_available)}%`}} /></div>
        <p className="learning-note">This measures studied markers for currently published full chapters. It is <b>not</b> a completion certificate, quiz score, or a percent of all 220 planned track chapters.</p>
      </div>
      <section className="learning-resume" aria-label="Recently opened learning item"><div>
        <span className="academy-label">PICK UP WHERE YOU LEFT OFF</span>
        <h2>{summary.last_visited?.title ?? 'No chapter opened yet'}</h2>
        <p>{summary.last_visited ? `${summary.last_visited.course_id.toUpperCase()} · ${summary.last_visited.kind} · ${relativeTime(summary.last_visited.visited_at)}` : 'Open a course chapter to record your last learning location.'}</p>
      </div><div className="learning-resume-buttons"><button type="button" onClick={()=>onOpenLearning(summary.last_visited??undefined)}>{summary.last_visited?.kind==='assessment'?'Open Assessment Center ↗':'Continue learning ↗'}</button></div></section>
      <h2 className="learning-section-title">Progress by learning track</h2>
      <div className="learning-tracks">
        {summary.tracks.map(track=><div className="learning-track" key={track.id}>
          <div className="learning-track-heading"><strong>{track.name}</strong><span>{track.status==='full_course' ? `${track.studied}/${track.available} chapters studied · ${track.mastered} mastered` : `${track.studied}/${track.available} introductory lesson${track.available===1?'':'s'} studied`}</span></div>
          <div className="meter"><div style={{width:`${safePercent(track.studied,track.available)}%`}}/></div>
          <small>{track.status==='introductory_preview'?`Introduction only · ${track.planned_chapters} planned chapters not yet released`:'Full chapter content published · mastery requires an assessment'}</small>
          <button type="button" onClick={()=>onOpenLearning({course_id:track.id,item_id:track.id,kind:'course',title:track.name,visited_at:''})}>Open track ↗</button>
        </div>)}
      </div>
      <div className="learning-extras"><section><h2>Recent learning activity</h2>
        {summary.recent_visits.length ? <ol>{summary.recent_visits.slice(0,8).map(visit=><li key={`${visit.kind}:${visit.course_id}:${visit.item_id}`}><button type="button" onClick={()=>onOpenLearning(visit)}>{visit.title}</button><small>{visit.course_id.toUpperCase()} · {relativeTime(visit.visited_at)}</small></li>)}</ol> : <p>No lesson or chapter visits recorded yet. Start learning to populate this list.</p>}
      </section><section><h2>Previous Python preview</h2><p>{summary.legacy_python_completed}/{summary.legacy_python_total} original introductory lessons completed.</p><button type="button" onClick={onOpenLegacy}>Open saved fundamentals ↗</button>
        <h2>Learning recommendations</h2><p>{summary.weak_topic_count ? `${summary.weak_topic_count} weak topic${summary.weak_topic_count===1?'':'s'} identified by real assessment answers. Review them in Assessment Center.` : 'No weak topics recorded yet. Take an assessment to build your personalized revision list.'}</p>
        <p className="learning-note">Course completion and capstone approval are tracked separately; no course is marked completed automatically.</p>
      </section></div>
    </>}
  </section>;
}
