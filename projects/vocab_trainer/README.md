# vocab-trainer

A command-line trainer for English vocabulary with spaced repetition (the Leitner system).
Add words with their Ukrainian translations, and the trainer decides which ones to review each day.

A practice project for the GoIT Python course.

## Features

- Five commands: `add`, `quiz`, `list`, `stats`, `backup`
- Spaced repetition: words you know well come back less often
- Several translations per word (`бігти/керувати`)
- Answers are normalized: case and extra spaces don't matter
- Input validation with clear error messages
- Corrupted lines in the data file are skipped with a warning, not a crash
- Colored output (`colorama`)
- One-command backup to a zip archive

## Requirements

- Python 3.14+ (uses `date.strptime`)
- `colorama`

## Installation

```powershell
cd projects/vocab_trainer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Linux/macOS activate with `source .venv/bin/activate`.

## Usage

Run all commands from the `vocab_trainer` folder with the virtual environment activated.

```powershell
python main.py add <word> <translation[/translation...]>
python main.py quiz [count]
python main.py list
python main.py stats
python main.py backup
```

### add

```powershell
python main.py add "apple" "яблуко"
python main.py add "run" "бігти/керувати"
```

```
Додано: run → бігти, керувати
```

A new word gets level 1 and is due today.

### quiz

```powershell
python main.py quiz        # up to 10 words
python main.py quiz 5      # up to 5 words
```

```
Слів на сьогодні: 2. Введи переклад, q — вихід.
run → бігти
✓
apple → груша
✗ правильно: яблуко
Результат: 1/2 (50%)
```

Type `q` to stop early. Only the answered words are updated.

### list

```
word            translations         level           next review
apple           яблуко               1               2026-12-15
run             бігти, керувати      2               2026-12-16
```

### stats

```
Всього слів: 5
На сьогодні: 2
Рівень 1: ██ 2
Рівень 2:  0
Рівень 3: █ 1
Рівень 4: ██ 2
Рівень 5:  0
```

### backup

```
Бекап збережено: ...\data\backups\words_2026-12-14.zip
```

One backup per day; a second backup on the same day overwrites the first.

### Exit codes

`0` on success (an empty dictionary is not an error), `1` on invalid input or an unknown command.

## How it works

Every word has a level from 1 to 5.

- Correct answer: level goes up by 1 (max 5)
- Wrong or empty answer: level drops to 1

The next review date is today plus the interval of the **new** level:

| Level            | 1   | 2   | 3   | 4   | 5   |
| ---------------- | --- | --- | --- | --- | --- |
| Review in (days) | 1   | 2   | 4   | 7   | 14  |

`quiz` picks words whose review date is today or earlier, in random order.

## Data format

Words are stored in `data/words.txt` (UTF-8), one word per line:

```
run;бігти/керувати;3;2026-12-14
```

| Field        | Example          | Meaning                  |
| ------------ | ---------------- | ------------------------ |
| word         | `run`            | English word, lowercase  |
| translations | `бігти/керувати` | separated by `/`, sorted |
| level        | `3`              | 1–5                      |
| next review  | `2026-12-14`     | ISO date                 |

A line with the wrong number of fields, an invalid level, a bad date, or an invalid word is reported as corrupted and skipped.

The `data/` folder is not tracked by git.

## Project structure

```
vocab_trainer/
├── main.py            # entry point: sys.argv → command
├── requirements.txt
├── README.md
├── data/              # words.txt and backups/ (ignored by git)
└── vocab/
    ├── __init__.py    # public API, __all__
    ├── config.py      # paths and settings
    ├── text.py        # normalization and validation (regex)
    ├── storage.py     # reading/writing words.txt, zip backup
    ├── scheduler.py   # levels and review dates
    ├── quiz.py        # word selection, quiz loop, results
    ├── display.py     # colors and formatting
    └── stats.py       # statistics
```

The logic modules don't print anything and don't read the keyboard.
`main.py` connects them: for example, it passes `input` and `show_feedback`
into `run_quiz`, so the quiz itself can be tested with fake input.

## Tests

Each module has tests in its `if __name__ == "__main__":` block:

```powershell
python -m vocab.text
python -m vocab.storage
python -m vocab.scheduler
python -m vocab.quiz
python -m vocab.display
python -m vocab.stats
```

Each prints `All tests passed`.

## What I practiced

- Strings and regular expressions: `re.sub`, `re.fullmatch`
- Collections: sets for translations, dicts, comprehensions, `{**entry}`
- Mutability: functions return new objects instead of changing their input
- Functions as arguments: `ask` and `show` in `run_quiz`, a command dispatch dict
- `datetime`, `timedelta`, `random.sample`
- Files: `pathlib`, UTF-8, `try/except`, `zipfile`
- Packages: `__init__.py`, `__all__`, relative imports, `python -m`
- `sys.argv`, `sys.exit`, `sys.stderr`, exit codes
- Virtual environments and `requirements.txt`
