"""Additive Phase 3.1 learning progress, separate from Phase 1/2 lesson_progress.

Creates an SQLite online backup before the very first Phase 3.1 schema addition.
"""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from .database import connect, database_path

TABLE = 'course_lesson_progress'


def ensure_schema() -> None:
    with connect() as db:
        exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone()
        if exists:
            return
        db_file = database_path()
        # Snapshot is made before creating new tables, when the DB contains
        # Phase 1 and 2 progress. No broad filename scans or deletions.
        if db_file.exists():
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            backup_file = Path(str(db_file) + f'.pre-phase3-1-{stamp}.bak')
            suffix = 1
            while backup_file.exists():
                backup_file = Path(str(db_file) + f'.pre-phase3-1-{stamp}-{suffix}.bak')
                suffix += 1
            # SQLite's backup API creates a consistent snapshot even if WAL is used.
            snapshot = sqlite3.connect(str(backup_file))
            try:
                db.backup(snapshot)
            except BaseException:
                snapshot.close()
                backup_file.unlink(missing_ok=True)
                raise
            finally:
                snapshot.close()
        db.execute(f'''CREATE TABLE IF NOT EXISTS {TABLE} (
            lesson_id TEXT PRIMARY KEY,
            course_id TEXT NOT NULL,
            completed_at TEXT NOT NULL
        )''')
        db.execute(f'CREATE INDEX IF NOT EXISTS idx_course_lesson_progress_course ON {TABLE}(course_id)')
        db.commit()


def completed_ids(course_id: str | None = None) -> list[str]:
    with connect() as db:
        if course_id is None:
            rows = db.execute(f'SELECT lesson_id FROM {TABLE} ORDER BY lesson_id')
        else:
            rows = db.execute(f'SELECT lesson_id FROM {TABLE} WHERE course_id=? ORDER BY lesson_id', (course_id,))
        return [str(row['lesson_id']) for row in rows]


def mark_lesson(lesson_id: str, course_id: str, completed: bool) -> None:
    with connect() as db:
        if completed:
            db.execute(f'''INSERT INTO {TABLE}(lesson_id, course_id, completed_at) VALUES (?, ?, ?)
                ON CONFLICT(lesson_id) DO UPDATE SET
                course_id=excluded.course_id, completed_at=excluded.completed_at''',
                (lesson_id, course_id, datetime.now(timezone.utc).isoformat()))
        else:
            db.execute(f'DELETE FROM {TABLE} WHERE lesson_id=? AND course_id=?', (lesson_id, course_id))
        db.commit()
