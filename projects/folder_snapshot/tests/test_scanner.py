from collections.abc import Iterable
from pathlib import Path

import pytest

from snapshot.scanner import iter_files

# =============== Helpers


def _make_files(root: Path, names: list[str]) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(b"content")


def _relative_paths(root: Path, files: Iterable[Path]) -> list[str]:
    return [path.relative_to(root).as_posix() for path in files]


# =============== iter_files


def test_iter_files_nested(tmp_path: Path):
    files = ["z.txt", "a.txt", "docs/b.txt", "docs/deep/c.txt"]
    _make_files(tmp_path, files)
    relatives = _relative_paths(tmp_path, iter_files(tmp_path))

    assert relatives == ["a.txt", "docs/b.txt", "docs/deep/c.txt", "z.txt"]


def test_iter_files_without_files(tmp_path: Path):
    root = tmp_path / "empty"
    root.mkdir(exist_ok=True, parents=True)
    relative = _relative_paths(tmp_path, iter_files(tmp_path))

    assert relative == []


def test_iter_files_missing_root(tmp_path: Path):
    gen = iter_files(tmp_path / "missing")
    with pytest.raises(FileNotFoundError):
        next(gen)


# =============== iter_files with ignore


def test_iter_files_skips_default_dirs(tmp_path: Path):
    files = ["a.txt", ".git/config", "docs/__pycache__/b.pyc"]
    _make_files(tmp_path, files)
    relatives = _relative_paths(tmp_path, iter_files(tmp_path))

    assert relatives == ["a.txt"]


def test_iter_files_custom_ignored(tmp_path: Path):
    files = ["a.txt", "build/b.txt", "docs/build/c.txt", "docs/d.txt"]
    _make_files(tmp_path, files)

    gen = iter_files(tmp_path, frozenset({"build"}))
    relatives = _relative_paths(tmp_path, gen)

    assert relatives == ["a.txt", "docs/d.txt"]


def test_iter_files_keeps_file_with_ignored_name(tmp_path: Path):
    files = ["build"]
    _make_files(tmp_path, files)

    gen = iter_files(tmp_path, frozenset({"build"}))
    relatives = _relative_paths(tmp_path, gen)

    assert relatives == ["build"]
