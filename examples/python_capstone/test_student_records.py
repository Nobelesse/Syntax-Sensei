"""Run with python -m unittest discover -s examples/python_capstone -v."""
from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from student_records import connect, add_student, record_score, students, summary, export_csv

class StudentRecordsTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db=connect(Path(self.temp.name)/'school.sqlite3')
        self.addCleanup(self.db.close)
    def test_empty_database(self):
        self.assertEqual(summary(self.db),{'students':0,'students_with_scores':0,'class_average':None})
    def test_insert_and_average(self):
        add_student(self.db,1,'Asha');record_score(self.db,1,'Math',80);record_score(self.db,1,'English',100)
        self.assertEqual(students(self.db)[0]['average'],90.0)
        self.assertEqual(summary(self.db)['class_average'],90.0)
    def test_invalid_marks_do_not_insert(self):
        add_student(self.db,1,'Mira')
        for score in [-1,101,True,25.2,'70']:
            with self.assertRaises(ValueError):record_score(self.db,1,'Math',score)
        self.assertEqual(students(self.db)[0]['subject_count'],0)
    def test_duplicate_id_rejected(self):
        add_student(self.db,1,'Mira')
        with self.assertRaises(Exception):add_student(self.db,1,'Asha')
    def test_missing_student_rejected(self):
        with self.assertRaises(LookupError):record_score(self.db,999,'Math',90)
    def test_csv_exports_and_refuses_overwrite(self):
        add_student(self.db,1,'Asha')
        dest=Path(self.temp.name)/'report.csv'
        self.assertEqual(export_csv(self.db,dest),1)
        self.assertIn('Asha',dest.read_text(encoding='utf8'))
        with self.assertRaises(FileExistsError):export_csv(self.db,dest)

if __name__=='__main__':unittest.main()
