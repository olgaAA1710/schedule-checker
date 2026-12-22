import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from schedule_checker import check, read_rows


def row(start, end, group="A", teacher="T", day="2026-09-01"):
    return {"date": day, "start": start, "end": end, "group": group, "teacher": teacher}


def run(*rows, **kw):
    return check(enumerate(rows, 2), **kw)


class Tests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(run(row("10:00", "11:00"), row("11:00", "12:00")), [])

    def test_teacher_overlap(self):
        found = run(row("10:00", "11:00"), row("10:30", "11:30", group="B"))
        self.assertEqual(len(found), 1)
        self.assertIn("teacher 'T'", found[0])

    def test_gap(self):
        rows = row("10:00", "11:00"), row("11:20", "12:00", teacher="U")
        self.assertEqual(run(*rows, min_gap=20), [])
        self.assertIn("break is 20 min", run(*rows, min_gap=60)[0])

    def test_different_days(self):
        self.assertEqual(run(row("10:00", "11:00"), row("10:00", "11:00", day="02.09.2026")), [])

    def test_bad_values(self):
        self.assertEqual(len(run(row("25:00", "11:00"), row("12:00", "11:00"))), 2)

    def test_semicolon_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "s.csv")
            path.write_text("Date;Start;End;Group\n01.09.2026;10:00;11:00;A\n", encoding="utf-8-sig")
            self.assertEqual(check(read_rows(path)), [])


if __name__ == "__main__":
    unittest.main()
