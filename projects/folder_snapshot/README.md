# Folder Snapshot

A small command-line tool that shows what changed in a folder: which files were added, changed, or deleted since the last snapshot.

Built as a mini project for the GoIT Python course (magic methods, iterators, generators, context managers). It uses only the standard library.

## Usage

Requires **Python 3.14+**.

```bash
cd projects/folder_snapshot
```

| Command                        | What it does                               |
| ------------------------------ | ------------------------------------------ |
| `python main.py save <folder>` | Take a snapshot of the folder and save it  |
| `python main.py diff <folder>` | Compare the folder with its saved snapshot |

`diff` only shows changes. The saved snapshot is replaced only by `save`.

## Example

```text
$ python main.py save demo
Saved: 2 files

$ python main.py diff demo
+ c.txt (5 B)
~ a.txt (9 B)
- b.txt (5 B)
added: 1, changed: 1, deleted: 1
```

`+` added, `~` changed, `-` deleted.

## How it works

- Files are compared by the SHA-256 hash of their content, so saving a file without changes is not reported.
- Files are matched by path, so a renamed file is shown as deleted and added.
- `.git`, `.venv`, and `__pycache__` are skipped.
- A snapshot is written to a temporary file first and then replaces the old one, so an error while saving does not damage it.
- Each folder has its own snapshot in `data/`, named after the folder and a hash of its full path.

## Project structure

```text
folder_snapshot/
├── main.py              # entry point: save and diff commands
├── snapshot/
│   ├── __init__.py      # public API of the package (__all__)
│   ├── config.py        # paths and settings
│   ├── models.py        # FileInfo, SnapshotDiff, exceptions
│   ├── scanner.py       # generator that walks the folder
│   ├── collection.py    # Snapshot: len, in, for, new - old
│   ├── storage.py       # safe writing, saving and loading JSON
│   └── display.py       # generator of output lines
├── tests/               # pytest
└── data/                # saved snapshots (not in git)
```

## Tests

```bash
pip install pytest
python -m pytest
```

## What I practised

- magic methods: `__len__`, `__contains__`, `__getitem__`, `__iter__`, `__sub__`, `__bool__`, `__str__`
- recursive generators with `yield from`
- a context manager with `@contextmanager` that cleans up after an error
- frozen dataclasses and `@classmethod` constructors
- custom exceptions with a common base class
- hashing files in chunks with `hashlib`
