"""Reviewed offline Python capstone reference: student records & scores.

Educational sample: run this CLI only when you explicitly choose to do so.
It never connects to the network and does not execute learner-supplied Python.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sqlite3


def connect(db_path: Path) -> sqlite3.Connection:
    """Open a user-selected SQLite database; create parent only for CLI path."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(db_path))
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    db.execute('''CREATE TABLE IF NOT EXISTS students(
       student_id INTEGER PRIMARY KEY CHECK(student_id > 0),
       name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 100)
    )''')
    db.execute('''CREATE TABLE IF NOT EXISTS grades(
       student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
       subject TEXT NOT NULL CHECK(length(trim(subject)) BETWEEN 1 AND 60),
       score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
       PRIMARY KEY(student_id, subject)
    )''')
    db.commit()
    return db


def positive_id(value: object) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError('Student ID must be a positive integer.')
    return value


def checked_name(value: str, limit: int, label: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError(f'{label} must contain 1–{limit} nonblank characters.')
    return value.strip()


def checked_score(value: object) -> int:
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError('Score must be an integer between 0 and 100.')
    return value


def add_student(db: sqlite3.Connection, student_id: int, name: str) -> None:
    student_id=positive_id(student_id)
    name=checked_name(name,100,'Student name')
    with db:
        db.execute('INSERT INTO students(student_id,name) VALUES (?,?)',(student_id,name))


def record_score(db: sqlite3.Connection, student_id: int, subject: str, score: int) -> None:
    student_id=positive_id(student_id)
    subject=checked_name(subject,60,'Subject')
    score=checked_score(score)
    with db:
        if db.execute('SELECT 1 FROM students WHERE student_id=?',(student_id,)).fetchone() is None:
            raise LookupError('Student ID does not exist.')
        db.execute('''INSERT INTO grades(student_id,subject,score) VALUES (?,?,?)
                      ON CONFLICT(student_id,subject) DO UPDATE SET score=excluded.score''',
                   (student_id,subject,score))


def students(db: sqlite3.Connection) -> list[dict]:
    rows=db.execute('''SELECT s.student_id,s.name,
        COUNT(g.score) AS subject_count,
        ROUND(AVG(g.score),2) AS average
        FROM students s LEFT JOIN grades g ON g.student_id=s.student_id
        GROUP BY s.student_id,s.name ORDER BY s.student_id''').fetchall()
    return [dict(row) for row in rows]


def summary(db: sqlite3.Connection) -> dict:
    rows=students(db)
    scored=[row['average'] for row in rows if row['average'] is not None]
    return {'students':len(rows),'students_with_scores':len(scored),
            'class_average':round(sum(scored)/len(scored),2) if scored else None}


def export_csv(db: sqlite3.Connection, dest: Path) -> int:
    # Explicit command chosen by the user. No automatic overwrite from the tutor.
    if dest.exists():
        raise FileExistsError('Refusing to overwrite an existing CSV file.')
    rows=students(db)
    with dest.open('x',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['student_id','name','subject_count','average'])
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main(argv: list[str]|None=None) -> int:
    parser=argparse.ArgumentParser(description='Offline Student Records Python capstone')
    parser.add_argument('--db',type=Path,default=Path('student_records.sqlite3'))
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('init');sub.add_parser('list');sub.add_parser('summary')
    add=sub.add_parser('add');add.add_argument('id',type=int);add.add_argument('name')
    grade=sub.add_parser('score');grade.add_argument('id',type=int);grade.add_argument('subject');grade.add_argument('value',type=int)
    export=sub.add_parser('export');export.add_argument('file',type=Path)
    args=parser.parse_args(argv)
    try:
        with connect(args.db) as db:
            if args.command=='init': print('Database ready')
            elif args.command=='add':add_student(db,args.id,args.name);print('Student added')
            elif args.command=='score':record_score(db,args.id,args.subject,args.value);print('Score saved')
            elif args.command=='list':
                for student in students(db): print(student)
            elif args.command=='summary':print(summary(db))
            elif args.command=='export':print(f'Exported {export_csv(db,args.file)} student records')
    except (ValueError,LookupError,FileExistsError,sqlite3.IntegrityError) as error:
        parser.exit(2,f'Error: {error}\n')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
