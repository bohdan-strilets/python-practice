from collections.abc import Iterator
from pathlib import Path

from snapshot.config import IGNORED_DIRS


def iter_files(root: Path, ignored: frozenset[str] = IGNORED_DIRS) -> Iterator[Path]:
    entries = sorted(root.iterdir())
    for entry in entries:
        if entry.is_dir():
            if entry.name in ignored:
                continue
            yield from iter_files(entry, ignored)
        elif entry.is_file():
            yield entry
