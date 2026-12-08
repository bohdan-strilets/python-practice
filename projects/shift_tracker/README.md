# Shift Tracker

A small command-line tool for keeping a production log: how many sheets went through the machine on each shift.
Records are stored in a plain text file. The tool shows them as a table, calculates statistics for any period, and creates zip backups.

Built as a mini project for the GoIT Python course (module 9: modules, packages, virtual environments) and reuses work from earlier topics: files and `pathlib`, `datetime`, error handling, archives.

## Installation

Requires **Python 3.14+** (dates are parsed with `date.strptime`).

```bash
cd projects/shift_tracker
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

| Command                              | What it does                      |
| ------------------------------------ | --------------------------------- |
| `python main.py add 2026-12-08 4500` | Add a shift: date and sheet count |
| `python main.py list`                | Table of all shifts               |
| `python main.py list 7`              | Shifts from the last 7 days       |
| `python main.py stats`               | Statistics for all time           |
| `python main.py stats 7`             | Statistics for the last 7 days    |
| `python main.py backup`              | Zip archive of the log            |
| `python main.py help`                | Show help                         |

Invalid input never crashes the tool. It prints a clear error in red and exits with code `1`:

```text
$ python main.py add 2030-01-01 4500
Дата не може бути в майбутньому: 2030-01-01

$ python main.py add 2026-12-08 сто
Кількість має бути невід'ємним числом, отримано: сто
```

## Example

```text
$ python main.py list
                 Production
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃   №   ┃ Дата                 ┃     Аркуші ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│   1   │ 01.12.2026           │      5 400 │
│   2   │ 02.12.2026           │      3 150 │
│   3   │ 03.12.2026           │      4 200 │
│   4   │ 04.12.2026           │      6 800 │
│   5   │ 08.12.2026           │      4 500 │
└───────┴──────────────────────┴────────────┘

$ python main.py stats
                 Statistics
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Тип                 ┃ Значення            ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ Сума                │ 18 650              │
│ В середньому        │ 4 662.5             │
│ Медіана             │ 4 350.0             │
│ Найкраща зміна      │ 04.12.2026 - 6 800  │
└─────────────────────┴─────────────────────┘
```

In the terminal the best shift is highlighted in green.

## Project structure

```text
shift_tracker/
├── main.py            # entry point: reads sys.argv and runs a command
├── tracker/           # the package
│   ├── __init__.py    # public API of the package (__all__)
│   ├── config.py      # paths and settings, built from the project root
│   ├── storage.py     # reading and writing the log, input validation
│   ├── stats.py       # total, average, median, best shift, period filter
│   ├── display.py     # tables and number / date formatting (rich)
│   └── backup.py      # zip archives with a timestamp in the name
├── data/              # shifts.txt — created on the first "add" (not in git)
├── backups/           # archives — created on the first "backup" (not in git)
└── requirements.txt
```

The log is a plain text file, one shift per line:

```text
2026-12-01;5400
2026-12-02;3150
```

Broken lines are skipped when reading, so a damaged line never breaks the whole log.

## What I practised

- splitting code into modules and a package, `__init__.py` and `__all__`
- absolute imports inside a package, running modules with `python -m`
- paths built from `__file__` instead of the current working directory
- command-line arguments with `sys.argv`, exit codes with `sys.exit`
- a command dispatcher built on a dictionary instead of `if / elif`
- validating input in one place and raising `ValueError` with a clear message
- virtual environments, `pip`, `requirements.txt`
- working with a third-party library from its documentation (`rich`)

## Dependencies

- [rich](https://github.com/Textualize/rich) — tables and colours in the terminal
