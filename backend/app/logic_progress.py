"""Phase 3.2 studied markers reuse the additive Phase 3.1 progress table.

A consistent database snapshot is created before the first Phase 3.2 write.
The backup is retained independently of source-code rollback.
"""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from threading import Lock

from . import course_progress
from .database import connect, database_path

_LOCK = Lock()


def _backup_before_first_write() -> None:
    with _LOCK:
        db_file = database_path()
        if not db_file.exists():
            raise RuntimeError('Cannot back up the missing progress database')
        marker = db_file.name + '.pre-phase3-2-*.bak'
        if any(db_file.parent.glob(marker)):
            return
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        backup_file = Path(str(db_file) + f'.pre-phase3-2-{stamp}.bak')
        suffix = 1
        while backup_file.exists():
            backup_file = Path(str(db_file) + f'.pre-phase3-2-{stamp}-{suffix}.bak')
            suffix += 1
        with connect() as source:
            target = sqlite3.connect(str(backup_file))
            try:
                source.backup(target)
            except BaseException:
                target.close()
                backup_file.unlink(missing_ok=True)
                raise
            finally:
                target.close()


def mark_studied(chapter_id: str, studied: bool) -> None:
    _backup_before_first_write()
    course_progress.mark_lesson(chapter_id, 'logic', studied)
