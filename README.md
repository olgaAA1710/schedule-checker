# Schedule Checker

A small command-line tool that finds mistakes in class schedules:

- overlapping lessons for the same group, teacher or room
- breaks that are too short for a group or teacher
- invalid dates and times

Your schedule stays on your computer. The tool does not change the file.

## Usage

Requires Python 3.9 or later.

```
python schedule_checker.py examples/schedule.csv --min-gap 60
```

For Excel files, first run `pip install openpyxl`. Only the active sheet is checked.

## File format

The first row must contain column names.

| Column | Required | Example |
|---|---|---|
| date | yes | 2026-09-01 or 01.09.2026 |
| start | yes | 14:00 |
| end | yes | 15:00 |
| group | yes | Group A |
| teacher | no | Teacher 1 |
| room | no | 101 |

CSV files may use commas or semicolons and must be saved as UTF-8.

Exit codes: `0` no problems, `1` problems found, `2` the file could not be read.

## Tests

```
python -m unittest discover tests
```

## License

MIT
