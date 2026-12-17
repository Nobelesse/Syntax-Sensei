"""Phase 3.1 offline catalog inventory validation (run from project scripts)."""
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.course_engine import catalog  # noqa: E402


def validate_inventory() -> tuple[int, int, int, int]:
    data = catalog()
    tracks = data["courses"]
    lessons = data["lessons"]
    chapters = sum(len(course["chapters"]) for course in tracks)
    glossary = sum(len(terms) for terms in data.get("concepts", {}).values())
    expected = (12, 220, 12, 36)
    actual = (len(tracks), chapters, len(lessons), glossary)
    if actual != expected:
        raise ValueError(
            "Unexpected curriculum inventory: "
            f"tracks={actual[0]}, chapters={actual[1]}, "
            f"preview_lessons={actual[2]}, reviewed_terms={actual[3]}; "
            f"expected {expected}."
        )
    course_ids = {course["id"] for course in tracks}
    if len(course_ids) != len(tracks):
        raise ValueError("Duplicate course IDs detected")
    for lesson in lessons:
        if lesson["course_id"] not in course_ids:
            raise ValueError(f"Unknown course for lesson {lesson['id']}")
    return actual


def main() -> int:
    try:
        tracks, chapters, lessons, terms = validate_inventory()
    except Exception as exc:
        print(f"FAIL: Phase 3.1 inventory check: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: {tracks} tracks; {chapters} chapter outlines; "
        f"{lessons} preview lessons; {terms} reviewed glossary entries."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
