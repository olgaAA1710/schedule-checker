#!/usr/bin/env python3
"""Find overlaps and short breaks in class schedules (CSV or XLSX)."""
import argparse
import csv
import sys
from datetime import date, datetime, time
from itertools import combinations
from pathlib import Path

REQUIRED = ("date", "start", "end", "group")
RESOURCES = ("group", "teacher", "room")


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            pass
    raise ValueError(f"invalid date {value!r} (use YYYY-MM-DD or DD.MM.YYYY)")


def parse_time(value):
    if isinstance(value, datetime):
        return value.time()
    if isinstance(value, time):
        return value
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            return datetime.strptime(str(value).strip(), fmt).time()
        except ValueError:
            pass
    raise ValueError(f"invalid time {value!r} (use HH:MM)")


def read_rows(path):
    """Yield (row number, dict) for each non-empty row."""
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ValueError("XLSX support needs openpyxl: pip install openpyxl") from None
        table = list(load_workbook(path, read_only=True, data_only=True).active.values)
    else:
        with path.open(encoding="utf-8-sig", newline="") as f:
            text = f.read()
        first = text.split("\n", 1)[0]
        delimiter = ";" if first.count(";") > first.count(",") else ","
        table = list(csv.reader(text.splitlines(), delimiter=delimiter))
    if not table:
        raise ValueError("the file is empty")
    header = [str(c or "").strip().lower() for c in table[0]]
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        raise ValueError("missing columns: " + ", ".join(missing))
    for number, row in enumerate(table[1:], 2):
        if any(c not in (None, "") for c in row):
            yield number, dict(zip(header, row))


def check(rows, min_gap=0):
    """Return a list of problem descriptions."""
    problems, lessons = [], []
    for number, row in rows:
        try:
            day = parse_date(row.get("date"))
            start = datetime.combine(day, parse_time(row.get("start")))
            end = datetime.combine(day, parse_time(row.get("end")))
            if end <= start:
                raise ValueError("end must be later than start")
        except ValueError as error:
            problems.append(f"row {number}: {error}")
            continue
        names = {r: str(row.get(r) or "").strip() for r in RESOURCES}
        if not names["group"]:
            problems.append(f"row {number}: group is empty")
        lessons.append((start, end, number, names))
    lessons.sort(key=lambda item: item[:3])
    for a, b in combinations(lessons, 2):
        if a[0].date() != b[0].date():
            continue
        gap = (b[0] - a[1]).total_seconds() / 60
        for r in RESOURCES:
            if not a[3][r] or a[3][r].casefold() != b[3][r].casefold():
                continue
            where = f"rows {a[2]} and {b[2]}: {r} '{a[3][r]}' on {a[0].date()}"
            if gap < 0:
                problems.append(f"{where}: lessons overlap")
            elif gap < min_gap and r != "room":
                problems.append(f"{where}: break is {gap:g} min, expected {min_gap}")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="schedule in .csv or .xlsx format")
    parser.add_argument("--min-gap", type=int, default=0, metavar="MIN",
                        help="minimum break in minutes for a group or teacher")
    args = parser.parse_args(argv)
    try:
        problems = check(read_rows(args.file), args.min_gap)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print("\n".join(problems) if problems else "No problems found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
