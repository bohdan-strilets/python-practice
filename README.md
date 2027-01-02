# Python Practice

Practice tasks from the GoIT Python DSML + AI Engineer course: solved exercises, mentor notes and TODOs.

## Practice

| #   | Topic                                                    | Tasks                                                                     | Status               |
| --- | -------------------------------------------------------- | ------------------------------------------------------------------------- | -------------------- |
| 01  | Syntax, variables, data types, operators                 | [01_syntax_types_operators.py](practice/01_syntax_types_operators.py)     | ✅ 3 parts           |
| 02  | Strings and collections                                  | [02_strings_and_collections.py](practice/02_strings_and_collections.py)   | ✅ 9 tasks           |
| 03  | Conditional operators, loops                             | [03_conditions_and_loops.py](practice/03_conditions_and_loops.py)         | ✅ warm-up + 7 tasks |
| 04  | Functions, variable scope (LEGB), recursion              | [04_functions_scope.py](practice/04_functions_scope.py)                   | ✅ 6 tasks           |
| 05  | datetime, time, random, math                             | [05_datetime_random_math.py](practice/05_datetime_random_math.py)         | ✅ 6 tasks           |
| 06  | Regular expressions, advanced strings                    | [06_regex_and_strings.py](practice/06_regex_and_strings.py)               | ✅ 4 tasks           |
| 07  | Review: mutability, slices, zip / enumerate              | [07_review_mutability_slices.py](practice/07_review_mutability_slices.py) | ✅ 7 tasks           |
| 08  | Files, bytes, encodings, pathlib, shutil                 | [08_files_bytes_pathlib.py](practice/08_files_bytes_pathlib.py)           | ✅ 5 tasks           |
| 09  | collections, decimal, generators, functional programming | [09_collections_functional.py](practice/09_collections_functional.py)     | ✅ 8 tasks           |
| 10  | OOP: classes, dataclasses, Enum, inheritance, Protocol   | [10_oop_library.py](practice/10_oop_library.py)                           | ✅ 5 tasks           |
| 11  | Magic methods, iterators, generators, context managers   | [11_magic_methods.py](practice/11_magic_methods.py)                       | ✅ 7 tasks           |
| 12  | Serialization: JSON, CSV, pickle; copy and deepcopy      | [12_serialization_copy.py](practice/12_serialization_copy.py)             | ✅ 4 tasks           |

## Projects

| Project                                     | Description                                                                                | Topics                                                                                                            |
| ------------------------------------------- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| [shift_tracker](projects/shift_tracker)     | CLI production log: add shifts, tables, statistics, backups (`rich`)                       | modules, packages, `sys.argv`, venv, `pathlib`, error handling                                                    |
| [vocab_trainer](projects/vocab_trainer)     | CLI English vocabulary trainer with spaced repetition (Leitner system)                     | regex, sets, `datetime`, `zipfile`, `__all__`, functions as arguments, `sys.argv`                                 |
| [budget_tracker](projects/budget_tracker)   | CLI budget: transactions, reports, limits, bank statement import, export (`typer`, `rich`) | `dataclass`, `Enum`, `UserList`, `UserDict`, `Protocol`, `Decimal`, decorators, regex, `pytest`, `pyproject.toml` |
| [folder_snapshot](projects/folder_snapshot) | CLI folder diff: added, changed and deleted files since the last snapshot                  | magic methods, generators, `yield from`, `@contextmanager`, frozen `dataclass`, `hashlib`, JSON, `pytest`         |

## Tasks

### 01 — Syntax, variables, data types, operators

1. [Predict the output](practice/01_syntax_types_operators.py#L7): `/ // % **`, bool as a number, float precision
2. [Find the bug](practice/01_syntax_types_operators.py#L35): `input()` type, missing `f`, `.1f` rounding
3. [Time converter](practice/01_syntax_types_operators.py#L70): seconds → `1:02:05`

### 02 — Strings and collections

1. [Predict the output](practice/02_strings_and_collections.py#L9): slices, string methods, `is` vs `==`
2. [Name normalizer](practice/02_strings_and_collections.py#L39): full name and initials
3. [Palindrome](practice/02_strings_and_collections.py#L69): without `if`
4. [Team skills](practice/02_strings_and_collections.py#L110): set operations
5. [Shopping cart](practice/02_strings_and_collections.py#L147): dictionaries, `max` with `key=`
6. [List mutation](practice/02_strings_and_collections.py#L184): `insert`, `extend`, `append`, `pop`
7. [Text statistics](practice/02_strings_and_collections.py#L208): word counts, unique words, longest word
8. [Class journal](practice/02_strings_and_collections.py#L252): nested lists, `copy` vs `deepcopy`
9. [Cash register change](practice/02_strings_and_collections.py#L305): `//` and `%` without loops

### 03 — Conditional operators, loops

0. [FizzBuzz for one number](practice/03_conditions_and_loops.py#L9): conditions only
1. [Predict the output](practice/03_conditions_and_loops.py#L36): `range`, `while`, `break` / `continue`
2. [Find the bug](practice/03_conditions_and_loops.py#L86): off-by-one, infinite loop, removing while iterating
3. [FizzBuzz up to a limit](practice/03_conditions_and_loops.py#L130): one-line output and stats
4. [Time converter 2.0](practice/03_conditions_and_loops.py#L170): input validation
5. [Name normalizer 2.0](practice/03_conditions_and_loops.py#L210): any number of words
6. [Palindrome 2.0](practice/03_conditions_and_loops.py#L249): ignore punctuation
7. [Cash register 2.0](practice/03_conditions_and_loops.py#L287): banknote loop, "insufficient funds"

### 04 — Functions, scope (LEGB), recursion

1. [Predict the output](practice/04_functions_scope.py#L7): LEGB, `global`, `nonlocal`, shadowing built-ins
2. [Find the bug](practice/04_functions_scope.py#L110): `print` vs `return`, mutable default argument
3. [Prime numbers](practice/04_functions_scope.py#L160): `is_prime`, `primes_up_to`
4. [Password check](practice/04_functions_scope.py#L201): `any()` with generator expressions
5. [Word frequency](practice/04_functions_scope.py#L253): `clean_word`, `count_words`, `top_words`
6. [Recursion](practice/04_functions_scope.py#L308): `sum_digits`, `power`, `flatten`

### 05 — datetime, time, random, math

1. [Predict the output](practice/05_datetime_random_math.py#L14): leap years, `timedelta`, banker's rounding
2. [Birthday info](practice/05_datetime_random_math.py#L44): age, weekday, days until next birthday
3. [Reaction test](practice/05_datetime_random_math.py#L159): `perf_counter`, false starts
4. [Password generator](practice/05_datetime_random_math.py#L229): `secrets`, 10 000-password test
5. [Guess the number](practice/05_datetime_random_math.py#L297): attempts via `log2`
6. [Monte Carlo π](practice/05_datetime_random_math.py#L397): accuracy vs number of points

### 06 — Regular expressions, advanced strings

1. [Remove extra spaces](practice/06_regex_and_strings.py#L31): `re.sub` vs `split` + `join`, `\s`
2. [Shop receipt](practice/06_regex_and_strings.py#L88): `re.findall`, groups, `\b`, `sum(start=)`
3. [Production shift log](practice/06_regex_and_strings.py#L133): `split()` vs `split(" ")`, `strptime`, `except ... as e`
4. [Password check with regex](practice/06_regex_and_strings.py#L201): `re.search`, character classes, rules list

### 07 — Review: mutability, slices, zip / enumerate

1. [Predict, then check](practice/07_review_mutability_slices.py#L17): `b = a`, `+`, `sort` vs `sorted`, tuple with a list
2. [Same object or new?](practice/07_review_mutability_slices.py#L65): `id()`, `+=` vs `= +`, strings
3. [Find the bugs](practice/07_review_mutability_slices.py#L141): mutating input, returning `None`, discarded `strip()`
4. [Grid trap](practice/07_review_mutability_slices.py#L197): `[[0] * 3] * 3`, shared mutable values
5. [Slices only](practice/07_review_mutability_slices.py#L248): mask, strip edges, middle, rotate with `%`
6. [Shift report](practice/07_review_mutability_slices.py#L314): `enumerate(zip(...))`, `dict(zip(...))`, `min` with `key=`, length check via `set`, `try/except/else`
7. [Diff positions](practice/07_review_mutability_slices.py#L430): `enumerate(zip(...))`, any iterable, `raise` on length mismatch

### 08 — Files, bytes, encodings, pathlib, shutil

1. [Predict the output](practice/08_files_bytes_pathlib.py#L31): file modes, `\n`, `seek` / `tell`, `bytes`, `with_suffix`, `bytearray`
2. [Shift log](practice/08_files_bytes_pathlib.py#L84): mode `"a"`, skipping broken lines, EAFP, `__name__`
3. [Folder organizer](practice/08_files_bytes_pathlib.py#L181): `iterdir`, `shutil.move`, name conflicts, `setdefault`
4. [Encodings](practice/08_files_bytes_pathlib.py#L298): UTF-8 vs CP1251, `UnicodeDecodeError`, `raise`, `casefold`
5. [Backup](practice/08_files_bytes_pathlib.py#L400): `make_archive`, `unpack_archive`, timestamped names

### 09 — collections, decimal, generators, functional programming

1. [Coffee shop orders](practice/09_collections_functional.py#L52): `namedtuple`, `Counter` with summed quantities, `most_common`
2. [Grouping](practice/09_collections_functional.py#L97): `defaultdict(list / int / set)`, returning a plain `dict`
3. [Checkout queue](practice/09_collections_functional.py#L147): `deque`, `appendleft` / `popleft`, undo, `maxlen`
4. [Receipt](practice/09_collections_functional.py#L212): `Decimal` from strings, `quantize`, `ROUND_HALF_UP`, no float inside
5. [Reading orders](practice/09_collections_functional.py#L271): generators, `Iterator` vs `Iterable`, batches, exhausted generator
6. [Counter and markups](practice/09_collections_functional.py#L349): closures, `nonlocal`, currying, dict of functions
7. [Logger and cache](practice/09_collections_functional.py#L417): decorators, `*args` / `**kwargs`, `@wraps`, decorator order
8. [Comprehensions](practice/09_collections_functional.py#L495): list / set / dict comprehensions, `map`, `filter`, `any`, `all`

### 10 — OOP: classes, dataclasses, Enum, inheritance, Protocol

One mini-project — a library — where each task extends the previous one.

1. [Book and its status](practice/10_oop_library.py#L42): `Enum` + `auto()`, `@dataclass`, generated `__repr__`, default field order
2. [Library and custom exceptions](practice/10_oop_library.py#L97): exception hierarchy, `super().__init__`, protected `_books`, aggregation, `next(..., None)`
3. [Book collection](practice/10_oop_library.py#L210): `UserList`, methods returning their own class, method chaining, returning a copy
4. [Exporters](practice/10_oop_library.py#L261): polymorphism, duck typing, `typing.Protocol`, class vs instance, mypy
5. [E-books and audiobooks](practice/10_oop_library.py#L329): dataclass inheritance, `kw_only`, `super()`, multiple inheritance, MRO

### 11 — Magic methods, iterators, generators, context managers

One mini-project — a playlist — where each task builds on the previous ones.

1. [Track duration](practice/11_magic_methods.py#L40): `@property`, validating setter, `__str__` vs `__repr__`
2. [Parsing, comparing, adding](practice/11_magic_methods.py#L145): `@classmethod`, `@staticmethod`, `@total_ordering`, `NotImplemented`, `__radd__` for `sum()`
3. [Playlist container](practice/11_magic_methods.py#L236): `__len__`, `__getitem__`, `__setitem__`, `__contains__`
4. [Iterator and generator](practice/11_magic_methods.py#L367): `__iter__`, `__next__`, `StopIteration`, `yield from`, iterable vs iterator
5. [Functors](practice/11_magic_methods.py#L474): `__call__`, state between calls, class-based decorator, `update_wrapper`
6. [Generator with `send()`](practice/11_magic_methods.py#L554): running average, `close()`, `try/finally`
7. [Context managers](practice/11_magic_methods.py#L641): `__enter__` / `__exit__`, `@contextmanager`, rollback on error, copy vs reference

### 12 — Serialization: JSON, CSV, pickle; copying objects

One example — a car service journal — saved in different formats.

1. [Journal in JSON](practice/12_serialization_copy.py#L69): `json.dump` / `json.load`, `ensure_ascii`, `date` and `Decimal` as strings, custom exception
2. [Journal in CSV](practice/12_serialization_copy.py#L168): `DictWriter` / `DictReader`, `newline=""`, quoting, `InvalidOperation`, line numbers in errors
3. [Journal in pickle](practice/12_serialization_copy.py#L270): `__getstate__` / `__setstate__`, an open file inside an object, binary mode
4. [Copying a car](practice/12_serialization_copy.py#L368): `__copy__`, `__deepcopy__`, `memo`, sharing heavy data

## Homework

| #   | Repository / file                                                         |
| --- | ------------------------------------------------------------------------- |
| 03  | [goit-pycore-hw-03](https://github.com/bohdan-strilets/goit-pycore-hw-03) |
| 04  | [goit-pycore-hw-04](https://github.com/bohdan-strilets/goit-pycore-hw-04) |
| 05  | [goit-pycore-hw-05](https://github.com/bohdan-strilets/goit-pycore-hw-05) |
| 06  | [goit-pycore-hw-06](https://github.com/bohdan-strilets/goit-pycore-hw-06) |
| 07  | [goit-pycore-hw-07](https://github.com/bohdan-strilets/goit-pycore-hw-07) |