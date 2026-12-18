export interface LearningVisit {
  course_id: string;
  item_id: string;
  kind: 'chapter' | 'lesson' | 'course' | 'assessment' | 'legacy';
  title: string;
  visited_at: string;
}
export interface LearningTrack {
  id: string; name: string; status: 'full_course' | 'introductory_preview';
  available: number; studied: number; mastered: number; planned_chapters: number;
}
export interface LearningSummary {
  chapters_studied: number; chapters_available: number; chapters_mastered: number;
  study_percent: number;
  intro_lessons_studied: number; intro_lessons_available: number;
  legacy_python_completed: number; legacy_python_total: number;
  submitted_attempts: number; assessments_passed: number; weak_topic_count: number;
  tracks: LearningTrack[]; recent_visits: LearningVisit[]; last_visited: LearningVisit | null;
  course_completion_awarded: boolean; progress_basis: string;
}
export function safePercent(done: number, total: number): number {
  if (!Number.isFinite(done) || !Number.isFinite(total) || total <= 0) return 0;
  return Math.max(0, Math.min(100, Math.round(100 * done / total)));
}
export function validLearningSummary(data: LearningSummary | null | undefined): boolean {
  if (!data || data.progress_basis !== 'published_python_c_cpp_java_r_and_logic_chapters_only') return false;
  return Array.isArray(data.tracks) && data.tracks.length === 13 &&
    data.chapters_available === 100 && data.chapters_studied >= 0 &&
    data.chapters_studied <= 100;
}
export function relativeTime(value: string): string {
  const d = new Date(value);
  if (Number.isNaN(d.valueOf())) return 'Unknown time';
  return d.toLocaleString();
}
