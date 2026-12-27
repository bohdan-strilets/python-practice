# Budget Tracker

A command-line tool for tracking personal income and expenses.
It shows transactions as tables, builds monthly reports, watches category limits, imports bank statements, and exports data to CSV or JSON.

Built as a mini project for the GoIT Python course. It brings together OOP, collections, `Decimal`, generators, regular expressions, files, and decorators, and adds two new tools: Typer and pytest.

## Features

- A real `budget` command, installed from `pyproject.toml`
- Exact money calculations with `Decimal`, never `float`
- Filters by month, type, and category
- Monthly report: totals, balance, savings rate, top expenses
- Monthly limits per category with three statuses: ok, warning, exceeded
- Bank statement import that guesses categories and skips duplicates
- Export to CSV (opens in Excel) and JSON
- Zip backups
- Clear error messages instead of tracebacks

## Installation

Requires **Python 3.14+**.

```bash
cd projects/budget_tracker
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the project:

```bash
pip install -e .
```

## Usage

| Command                                     | What it does                                 |
| ------------------------------------------- | -------------------------------------------- |
| `budget add expense 45.50 food "Lidl"`      | Add an expense                               |
| `budget add income 5200 salary`             | Add an income, the description is optional   |
| `budget add expense 200 car -d 2026-11-05`  | Add a transaction with a date                |
| `budget list`                               | All transactions, newest first               |
| `budget list -m 2026-12 -t expense -c food` | Filter by month, type, and category          |
| `budget report`                             | Report for the current month                 |
| `budget report -m 2026-11`                  | Report for another month                     |
| `budget limit set food 800`                 | Set or change a monthly limit                |
| `budget limit show`                         | Limits and how much of them is used          |
| `budget limit remove food`                  | Remove a limit                               |
| `budget import statement.txt`               | Import a bank statement                      |
| `budget export csv -m 2026-12`              | Export to `exports/`, format: `csv` / `json` |
| `budget export json -o some/folder`         | Export to another folder                     |
| `budget backup`                             | Zip archive of all data                      |
| `budget --help`                             | Show help                                    |

Categories: `food`, `transport`, `car`, `home`, `entertainment`, `health`, `salary`, `other`.
`salary` is for income only.

Invalid input prints an error and exits with code `1`:

```text
$ budget add expense abc food
Сума має бути числом, отримано: abc

$ budget add expense 100 salary
Категорія 'salary' доступна тільки для доходів
```

An unknown category, type, or date format is rejected by Typer with code `2`.

## Example

```text
$ budget list
                    Транзакції
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━┓
┃ Дата       ┃         Сума ┃ Категорія ┃ Опис   ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━┩
│ 2026-12-20 │    -45.50 zł │ food      │ Lidl   │
│ 2026-12-15 │   -800.00 zł │ home      │ Czynsz │
│ 2026-12-10 │ +5 200.00 zł │ salary    │ Pensja │
└────────────┴──────────────┴───────────┴────────┘

$ budget report --month 2026-12
Звіт за 2026-12
Доходи: 5 200.00 zł
Витрати: 845.50 zł
Баланс: 4 354.50 zł
Заощаджено: 83.7%
 Витрати за категоріями
┏━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Категорія ┃ Витрачено ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━┩
│ home      │ 800.00 zł │
│ food      │  45.50 zł │
└───────────┴───────────┘
               Найбільші витрати
┏━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━┓
┃ Дата       ┃       Сума ┃ Категорія ┃ Опис   ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━┩
│ 2026-12-15 │ -800.00 zł │ home      │ Czynsz │
│ 2026-12-20 │  -45.50 zł │ food      │ Lidl   │
└────────────┴────────────┴───────────┴────────┘

$ budget limit show --month 2026-12
                        Ліміти за 2026-12
┏━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ Категорія ┃       Ліміт ┃ Витрачено ┃   Залишок ┃ Використано ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ home      │ 1 000.00 zł │ 800.00 zł │ 200.00 zł │       80.0% │
│ food      │   150.00 zł │  45.50 zł │ 104.50 zł │       30.3% │
└───────────┴─────────────┴───────────┴───────────┴─────────────┘
```

In the terminal income is green and expenses are red. The limit percentage is green below 80%, yellow from 80% to 100%, and red above 100%.

## Bank statement format

A text file, one transaction per line: date, amount, description.

```text
2026-12-15;-45,50;LIDL PRUSZKOW
2026-12-10;5 200,00;WYNAGRODZENIE GRUDZIEN
```

- A minus sign means an expense, otherwise it is an income
- The category is guessed from keywords in the description, `other` if nothing matches
- Empty lines and lines starting with `#` are ignored
- Invalid lines are reported and skipped, the rest is imported
- The file must be saved in UTF-8
- Transactions that are already saved are skipped, so importing the same file twice is safe

The statement file itself is never changed.

## Project structure

```text
budget_tracker/
├── budget/
│   ├── __init__.py     # public API of the package (__all__)
│   ├── cli.py          # Typer commands and the error-handling decorator
│   ├── display.py      # rich tables and money formatting
│   ├── models.py       # Transaction, enums, exceptions, amount validation
│   ├── collection.py   # TransactionList: filters, totals, sorting
│   ├── reports.py      # monthly summary, expenses by category, top expenses
│   ├── limits.py       # Limits and limit checks
│   ├── importer.py     # bank statement parsing (regex)
│   ├── storage.py      # reading and writing JSON
│   ├── exporters.py    # CSV and JSON exporters
│   ├── backup.py       # zip archives
│   ├── config.py       # paths and settings
│   └── messages.py     # all user-facing text
├── tests/              # pytest, one file per module
├── data/               # transactions.json, limits.json (not in git)
├── exports/            # exported files (not in git)
├── backups/            # archives (not in git)
└── pyproject.toml      # dependencies and the budget command
```

The logic modules never print anything: only `cli.py` and `display.py` talk to the user.

JSON files are written to a temporary file first and then replace the old one, so a crash while saving does not damage existing data.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

180 tests cover every module, including the commands themselves (Typer's `CliRunner`). They use temporary folders and never touch the real data.

## What I practised

- `dataclass` (including `frozen=True`), `Enum`, a custom exception hierarchy
- extending `UserList` and `UserDict`
- `Protocol`: a new export format needs only a new class and one line in a dictionary
- `Decimal` and rounding, `defaultdict`, `Counter`, generators
- regular expressions with named groups
- a decorator with `functools.wraps` for handling errors in one place
- `pathlib`, `json`, `csv`, `zipfile`, safe file writing
- packaging with `pyproject.toml` and an editable install
- pytest: fixtures, `parametrize`, `tmp_path`, `monkeypatch`, `capsys`

## Dependencies

- [Typer](https://github.com/fastapi/typer) — command-line interface
- [rich](https://github.com/Textualize/rich) — tables and colours in the terminal
- [pytest](https://github.com/pytest-dev/pytest) — tests (development only)
