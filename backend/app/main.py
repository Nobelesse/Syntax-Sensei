"""Syntax-Sensei Phase 2 local API: learning foundation plus offline Ollama."""

from contextlib import asynccontextmanager
import json
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import ollama_client
from .content import LESSONS, LESSON_IDS
from .database import completed_lesson_ids, initialize, set_completed
from . import course_engine, course_progress, logic_foundation, logic_progress, assessment_bank, assessment_storage, python_curriculum, c_curriculum, cpp_curriculum, java_curriculum, r_curriculum, learning_tracker


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize()
    course_progress.ensure_schema()
    assessment_storage.ensure_schema()
    learning_tracker.ensure_schema()
    yield


app = FastAPI(
    title="Syntax-Sensei Local API", version="0.2.0",
    description="Offline-first coding mentor and programming education",
    lifespan=lifespan,
    docs_url=None, redoc_url=None, openapi_url=None,
)


class ProgressUpdate(BaseModel):
    completed: bool


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=3000)


class AIChatRequest(BaseModel):
    model: str = Field(min_length=1, max_length=120)
    mode: Literal["chat", "explain", "debug", "hint"] = "chat"
    prompt: str = Field(default="", max_length=5000)
    code: str = Field(default="", max_length=12000)
    language: str = Field(default="", max_length=60)
    history: list[ChatTurn] = Field(default_factory=list, max_length=8)
    depth: Literal["quick", "balanced", "detailed"] = "detailed"


def progress_summary() -> dict:
    ids = completed_lesson_ids()
    return {"completed_ids": ids, "completed_count": len(ids), "total_lessons": len(LESSONS)}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "Syntax-Sensei", "version": "0.2.0"}


@app.get("/api/bootstrap")
def bootstrap() -> dict:
    return {
        "app": "Syntax-Sensei", "phase": 2,
        "description": "Offline-first learning and AI coding workspace",
        "lessons": LESSONS,
        "progress": progress_summary(),
        "features": {
            "learning_preview": "available",
            "local_progress": "available",
            "ai_chat": "available_local_ollama",
            "code_explanation": "available_local_ai_preview",
            "bug_assistance": "available_local_ai_preview",
            "guided_hints": "available_local_ai_preview",
            "full_courses": "python_c_cpp_published_other_tracks_preview",
            "course_catalog": "available_phase_3_1_preview",
            "quizzes": "available_offline_phase_3_3",
        },
    }


@app.post("/api/lessons/{lesson_id}/progress")
def update_progress(lesson_id: str, data: ProgressUpdate) -> dict:
    if lesson_id not in LESSON_IDS:
        raise HTTPException(status_code=404, detail="Unknown lesson")
    set_completed(lesson_id, data.completed)
    return {"message": "Progress saved", "progress": progress_summary()}


@app.get("/api/ai/status")
def ai_status() -> dict:
    return ollama_client.status()


@app.post("/api/ai/chat")
def ai_chat(data: AIChatRequest) -> dict:
    try:
        return ollama_client.chat(
            model=data.model,
            mode=data.mode,
            prompt=data.prompt,
            code=data.code,
            language=data.language,
            history=[turn.model_dump() for turn in data.history],
            depth=data.depth,
        )
    except ollama_client.OllamaError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error


class AIWarmupRequest(BaseModel):
    model: str = Field(min_length=1, max_length=120)


@app.post("/api/ai/warmup")
def ai_warmup(data: AIWarmupRequest) -> dict:
    """Called asynchronously by the extension; does not send user prompts."""
    try:
        return ollama_client.warmup(data.model)
    except ollama_client.OllamaError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error


@app.post("/api/ai/stream")
def ai_stream(data: AIChatRequest):
    """Forward local Ollama chunks as server-sent events to the trusted extension."""
    try:
        events = ollama_client.stream_chat(
            model=data.model, mode=data.mode, prompt=data.prompt, code=data.code,
            language=data.language, history=[turn.model_dump() for turn in data.history],
            depth=data.depth,
        )
    except ollama_client.OllamaError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error

    def body():
        try:
            for event in events:
                kind = event["type"]
                payload = {k: v for k, v in event.items() if k != "type"}
                yield "event: " + kind + "\ndata: " + json.dumps(payload, ensure_ascii=False) + "\n\n"
        except ollama_client.OllamaError as error:
            yield "event: error\ndata: " + json.dumps({"message": str(error)}) + "\n\n"

    return StreamingResponse(body(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# Phase 3.1 universal course engine. Do not confuse it with the legacy
# Python preview endpoints; they remain unchanged for backward compatibility.
@app.get("/api/courses")
def list_courses() -> dict:
    return {"courses": course_engine.courses(), "shared_logic": "planned_phase_3_2",
            "release": "phase3.5", "curriculum_status": "python_c_full_other_tracks_preview"}


@app.get("/api/courses/{course_id}")
def get_course(course_id: str) -> dict:
    course = course_engine.course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Unknown course")
    return {"course": course, "completed_ids": course_progress.completed_ids(course_id)}


@app.get("/api/course-lessons/{lesson_id}")
def get_course_lesson(lesson_id: str) -> dict:
    lesson = course_engine.lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Unknown course lesson")
    return {"lesson": lesson, "concepts": course_engine.concepts_for_lesson(lesson),
            "completed": lesson_id in course_progress.completed_ids(lesson['course_id'])}


@app.post("/api/course-lessons/{lesson_id}/progress")
def save_course_lesson_progress(lesson_id: str, data: ProgressUpdate) -> dict:
    lesson = course_engine.lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Unknown course lesson")
    course_progress.mark_lesson(lesson_id, lesson['course_id'], data.completed)
    return {"course_id": lesson['course_id'],
            "completed_ids": course_progress.completed_ids(lesson['course_id'])}


@app.get("/api/concept-lookup")
def get_reviewed_concept(course_id: str, term: str = Query(min_length=1, max_length=80)) -> dict:
    if not course_engine.course_by_id(course_id):
        raise HTTPException(status_code=404, detail="Unknown course")
    concept = course_engine.concept_by_term(course_id, term)
    if not concept:
        raise HTTPException(status_code=404, detail="No reviewed explanation for this term yet")
    return {"concept": concept, "source": "reviewed_offline_preview"}


# Phase 3.2 offline Programming Logic Foundation. Separate from the original
# 12-track preview catalog; chapter "studied" markers are not test passes.
@app.get("/api/logic")
def logic_index() -> dict:
    return {"course": logic_foundation.index(),
            "studied_ids": course_progress.completed_ids('logic')}


@app.get("/api/logic/{chapter_id}")
def logic_chapter(chapter_id: str) -> dict:
    chapter = logic_foundation.chapter_by_id(chapter_id)
    if not chapter:
        raise HTTPException(status_code=404, detail="Unknown logic chapter")
    return {"chapter": chapter,
            "studied": chapter_id in course_progress.completed_ids('logic')}


@app.post("/api/logic/{chapter_id}/progress")
def save_logic_progress(chapter_id: str, data: ProgressUpdate) -> dict:
    if not logic_foundation.chapter_by_id(chapter_id):
        raise HTTPException(status_code=404, detail="Unknown logic chapter")
    logic_progress.mark_studied(chapter_id, data.completed)
    return {"studied_ids": course_progress.completed_ids('logic'),
            "course_id": "logic", "status": "studied_only_not_assessed"}


@app.get("/api/logic-concept")
def logic_concept(chapter_id: str, term: str = Query(min_length=1, max_length=80)) -> dict:
    if not logic_foundation.chapter_by_id(chapter_id):
        raise HTTPException(status_code=404, detail="Unknown logic chapter")
    concept = logic_foundation.concept_by_term(chapter_id, term)
    if not concept:
        raise HTTPException(status_code=404, detail="No reviewed explanation in this chapter")
    return {"concept": concept, "source": "reviewed_offline_logic"}


# Phase 3.3 — offline, immutable-snapshot assessments and deterministic scoring.
# Previously published preview endpoints remain intact for compatibility.
class AssessmentSubmission(BaseModel):
    answers: dict[str, str | list[str]] = Field(default_factory=dict, max_length=50)


@app.get("/api/assessments")
def assessment_catalog() -> dict:
    return {"assessments": assessment_bank.available_assessments(),
            "release": "phase3.6", "offline": True,
            "scope_note": "Logic Foundation, Python, C, and C++ tests/finals published. Remaining tracks retain introductory previews; capstone review is separate.",
            "passing_percent": assessment_bank.PASS_PERCENT}


@app.get("/api/assessments/overview")
def assessment_overview() -> dict:
    return assessment_storage.overview()


@app.get("/api/assessments/history")
def assessment_history(assessment_id: str | None = Query(default=None, max_length=65)) -> dict:
    if assessment_id and not assessment_bank.for_id(assessment_id):
        raise HTTPException(status_code=404, detail="Unknown assessment")
    return {"attempts": assessment_storage.history(assessment_id)}


@app.get("/api/assessments/{assessment_id}")
def assessment_detail(assessment_id: str) -> dict:
    assessment = assessment_bank.for_id(assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not published")
    return {"assessment": assessment_bank.metadata(assessment)}


@app.post("/api/assessments/{assessment_id}/attempts", status_code=201)
def create_assessment_attempt(assessment_id: str) -> dict:
    try:
        return {"attempt": assessment_storage.start_attempt(assessment_id)}
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/api/attempts/{attempt_id}")
def read_assessment_attempt(attempt_id: str) -> dict:
    try:
        return {"attempt": assessment_storage.get_attempt(attempt_id)}
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/api/attempts/{attempt_id}/submit")
def submit_assessment_attempt(attempt_id: str, submission: AssessmentSubmission) -> dict:
    try:
        return {"attempt": assessment_storage.submit_attempt(attempt_id, submission.answers)}
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


# Phase 3.4 — full offline Python curriculum; old preview endpoints stay intact.
@app.get("/api/python")
def python_course_index() -> dict:
    return {"course": python_curriculum.index(), "release": "phase3.4"}


@app.get("/api/python/{chapter_id}")
def python_course_chapter(chapter_id: str) -> dict:
    chapter = python_curriculum.chapter_by_id(chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail="Unknown Python chapter")
    return {"chapter": chapter, "studied": chapter_id in course_progress.completed_ids('python')}


@app.post("/api/python/{chapter_id}/progress")
def python_course_progress(chapter_id: str, data: ProgressUpdate) -> dict:
    if python_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail="Unknown Python chapter")
    course_progress.mark_lesson(chapter_id, 'python', data.completed)
    return {"studied_ids": [x for x in course_progress.completed_ids('python') if python_curriculum.chapter_by_id(x)], "course_id": "python",
            "status": "studied_only_until_chapter_test_passed"}


@app.get("/api/python-concept")
def python_concept(chapter_id: str, term: str = Query(min_length=1, max_length=80)) -> dict:
    if python_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail="Unknown Python chapter")
    concept = python_curriculum.concept_for(chapter_id, term)
    if concept is None:
        raise HTTPException(status_code=404, detail="No reviewed explanation for this selection")
    return {"concept": concept, "source": "reviewed_offline_python_chapter"}


# Phase 3.4 follow-up: live, course-wide progress. No Ollama required.
class LearningVisit(BaseModel):
    course_id: str = Field(min_length=1, max_length=30)
    item_id: str = Field(min_length=1, max_length=80)
    kind: Literal['chapter', 'lesson', 'course', 'assessment', 'legacy']


@app.get('/api/learning/summary')
def get_learning_summary() -> dict:
    return learning_tracker.summary()


@app.post('/api/learning/visits')
def mark_learning_visit(data: LearningVisit) -> dict:
    try:
        return {'visit': learning_tracker.record_visit(data.course_id, data.item_id, data.kind)}
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

# Phase 3.5 — complete, reviewed C17 course. Uses pre-existing progress table.
@app.get('/api/c')
def c_course_index() -> dict:
    return {'course': c_curriculum.index(), 'release': 'phase3.5'}

@app.get('/api/c/{chapter_id}')
def c_course_chapter(chapter_id: str) -> dict:
    chapter = c_curriculum.chapter_by_id(chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail='Unknown C chapter')
    return {'chapter': chapter, 'studied': chapter_id in course_progress.completed_ids('c')}

@app.post('/api/c/{chapter_id}/progress')
def c_course_progress(chapter_id: str, data: ProgressUpdate) -> dict:
    if c_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail='Unknown C chapter')
    course_progress.mark_lesson(chapter_id, 'c', data.completed)
    return {'studied_ids': [x for x in course_progress.completed_ids('c') if c_curriculum.chapter_by_id(x)],
            'course_id':'c','status':'studied_only_until_chapter_test_passed'}

@app.get('/api/c-concept')
def c_concept(chapter_id: str, term: str = Query(min_length=1,max_length=80)) -> dict:
    if c_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail='Unknown C chapter')
    concept = c_curriculum.concept_for(chapter_id, term)
    if concept is None:
        raise HTTPException(status_code=404, detail='No reviewed explanation for this C selection')
    return {'concept': concept, 'source': 'reviewed_offline_c_chapter'}

# Phase 3.6 — approved complete C++20 course. Existing data and assessment
# identifiers remain unchanged; C++ progress uses the existing SQLite table.
@app.get('/api/cpp')
def cpp_course_index() -> dict:
    return {'course': cpp_curriculum.index(), 'release': 'phase3.6'}

@app.get('/api/cpp/{chapter_id}')
def cpp_course_chapter(chapter_id: str) -> dict:
    chapter=cpp_curriculum.chapter_by_id(chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404,detail='Unknown C++ chapter')
    return {'chapter':chapter,'studied':chapter_id in course_progress.completed_ids('cpp')}

@app.post('/api/cpp/{chapter_id}/progress')
def cpp_course_progress(chapter_id: str, data: ProgressUpdate) -> dict:
    if cpp_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404,detail='Unknown C++ chapter')
    course_progress.mark_lesson(chapter_id,'cpp',data.completed)
    return {'studied_ids':[x for x in course_progress.completed_ids('cpp') if cpp_curriculum.chapter_by_id(x)],
            'course_id':'cpp','status':'studied_only_until_chapter_test_passed'}

@app.get('/api/cpp-concept')
def cpp_concept(chapter_id: str,term: str=Query(min_length=1,max_length=80)) -> dict:
    if cpp_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404,detail='Unknown C++ chapter')
    concept=cpp_curriculum.concept_for(chapter_id,term)
    if concept is None:
        raise HTTPException(status_code=404,detail='No reviewed C++ explanation for this selection')
    return {'concept':concept,'source':'reviewed_offline_cpp_chapter'}


# Phase 3.7 — Java 17+ reviewed offline curriculum. No new SQLite tables.
@app.get('/api/java')
def java_course_index() -> dict:
    return {'course': java_curriculum.index(), 'release': 'phase3.7'}

@app.get('/api/java/{chapter_id}')
def java_course_chapter(chapter_id: str) -> dict:
    chapter = java_curriculum.chapter_by_id(chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail='Unknown Java chapter')
    return {'chapter': chapter, 'studied': chapter_id in course_progress.completed_ids('java')}

@app.post('/api/java/{chapter_id}/progress')
def java_course_progress(chapter_id: str, data: ProgressUpdate) -> dict:
    if java_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail='Unknown Java chapter')
    course_progress.mark_lesson(chapter_id, 'java', data.completed)
    return {'studied_ids': [x for x in course_progress.completed_ids('java')
                            if java_curriculum.chapter_by_id(x)],
            'course_id': 'java', 'status': 'studied_only_until_chapter_test_passed'}

@app.get('/api/java-concept')
def java_concept(chapter_id: str, term: str = Query(min_length=1, max_length=80)) -> dict:
    if java_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404, detail='Unknown Java chapter')
    concept = java_curriculum.concept_for(chapter_id, term)
    if concept is None:
        raise HTTPException(status_code=404, detail='No reviewed explanation for this Java selection')
    return {'concept': concept, 'source': 'reviewed_offline_java_chapter'}


# Phase 3.8 — offline R programming. Base-R examples execute only on the learner's
# explicit request outside the extension, never in a lesson/assessment endpoint.
@app.get('/api/r')
def r_course_index() -> dict:
    return {'course':r_curriculum.index(),'release':'phase3.8'}

@app.get('/api/r/{chapter_id}')
def r_course_chapter(chapter_id: str) -> dict:
    chapter=r_curriculum.chapter_by_id(chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail='Unknown R chapter')
    return {'chapter':chapter,'studied':chapter_id in course_progress.completed_ids('r')}

@app.post('/api/r/{chapter_id}/progress')
def r_course_progress(chapter_id: str,data: ProgressUpdate) -> dict:
    if r_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404,detail='Unknown R chapter')
    course_progress.mark_lesson(chapter_id,'r',data.completed)
    return {'studied_ids':[x for x in course_progress.completed_ids('r') if r_curriculum.chapter_by_id(x)],
            'course_id':'r','status':'studied_only_until_chapter_test_passed'}

@app.get('/api/r-concept')
def r_course_concept(chapter_id: str,term: str=Query(min_length=1,max_length=80)) -> dict:
    if r_curriculum.chapter_by_id(chapter_id) is None:
        raise HTTPException(status_code=404,detail='Unknown R chapter')
    concept=r_curriculum.concept_for(chapter_id,term)
    if concept is None:
        raise HTTPException(status_code=404,detail='No reviewed definition for this exact R selection')
    return {'concept':concept,'source':'reviewed_offline_r_chapter'}
