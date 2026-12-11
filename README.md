# BBPlus Local Viewer

A local SAT practice question viewer and extraction toolkit.

## Requirements
- Python 3
- Git

## Installation

Clone the repository:

    git clone https://github.com/HrishikeshLenin13/bbplus-extractor.git

Enter the folder:

    cd bbplus-extractor

Start the local server:

    bash setup.sh

Open in your browser:

    http://localhost:8000/output/viewer.html

## Features
- SAT Reading and Writing questions
- SAT Math questions
- Local browser viewer
- JSON and CSV support

## Data
Third-party question content is not included.
Users must provide their own authorized question data.

## Disclaimer
Independent educational project.
Not affiliated with College Board or BlueBookPlusPlus.


### Validate extracted JSONL offline

Run `python validate_jsonl.py PATH` to check record IDs, duplicate IDs, and answer
indexes without downloading or modifying data. The validator also rejects repeated
member names inside a JSON object, including nested choices, instead of silently
keeping the last value. For large files, add
`--max-errors 20` to keep only the first 20 record diagnostics while still
scanning every record and reporting the full `error_count`. Excessively nested
records are reported by line without stopping the scan. Use `--max-errors 0`
for a count-only report. Invalid input still exits with status 1.

Use `--format text` for a terminal summary with line numbers and the count of
omitted errors. JSON remains the default for scripts. The path `-` reads UTF-8
from standard input.

```sh
python validate_jsonl.py questions.jsonl --format text --max-errors 20
cat questions.jsonl | python validate_jsonl.py - --max-errors 20
```

For an export that should contain data, add `--min-records 1`. Blank lines
are ignored. Falling below the minimum fails validation even when all rows are
well formed, and JSON reports the shortfall in `minimum_records_error` alongside
any row diagnostics.
