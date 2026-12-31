import hashlib
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from snapshot.models import FileInfo, SnapshotDiff, hash_file

# =============== Samples


@pytest.fixture
def sample_file(tmp_path: Path) -> Path:
    path = tmp_path / "a.txt"
    path.write_bytes(b"hello")
    return path


# =============== hash_file


def test_hash_file(sample_file: Path):
    assert hash_file(sample_file) == hashlib.sha256(b"hello").hexdigest()


def test_hash_big_file(sample_file: Path):
    sample_file.write_bytes(b"a" * 200_000)
    assert hash_file(sample_file) == hashlib.sha256(b"a" * 200_000).hexdigest()


def test_hash_missing_file(tmp_path: Path):
    path = tmp_path / "missing.txt"
    with pytest.raises(FileNotFoundError):
        hash_file(path)


# =============== FileInfo


def test_file_info_str():
    info = FileInfo("docs/a.txt", 5, "abc")
    assert str(info) == "docs/a.txt (5 B)"


def test_file_info_is_frozen():
    info = FileInfo("docs/a.txt", 5, "abc")
    with pytest.raises(FrozenInstanceError):
        info.size = 10  # type: ignore


def test_file_info_equality():
    info_a = FileInfo("docs/a.txt", 5, "abc")
    info_b = FileInfo("docs/a.txt", 5, "abc")
    info_c = FileInfo("docs/a.txt", 5, "def")
    assert info_a == info_b
    assert info_a != info_c


# =============== FileInfo.from_path


def test_from_path(tmp_path: Path):
    dir_path = tmp_path / "docs"
    dir_path.mkdir(exist_ok=True, parents=True)
    doc_file = dir_path / "a.txt"
    doc_file.write_bytes(b"hello")

    file_info = FileInfo.from_path(path=doc_file, root=tmp_path)

    assert file_info.path == "docs/a.txt"
    assert file_info.size == 5
    assert file_info.digest == hashlib.sha256(b"hello").hexdigest()


def test_from_path_same_size_different_content(tmp_path: Path):
    file = tmp_path / "a.txt"
    file.write_bytes(b"cat")
    old = FileInfo.from_path(path=file, root=tmp_path)

    file.write_bytes(b"dog")
    new = FileInfo.from_path(path=file, root=tmp_path)

    assert old.size == new.size
    assert old != new


def test_from_path_outside_root(tmp_path: Path):
    root = tmp_path / "work"
    file = tmp_path / "a.txt"

    with pytest.raises(ValueError, match="File is outside the folder"):
        FileInfo.from_path(path=file, root=root)


# =============== SnapshotDiff __bool__ __str__


def test_diff_bool_empty():
    assert bool(SnapshotDiff((), (), ())) is False


def test_diff_bool_any_group():
    info = FileInfo("a.txt", 3, "111")
    added = SnapshotDiff((info,), (), ())
    changed = SnapshotDiff((), (info,), ())
    deleted = SnapshotDiff((), (), (info,))

    assert bool(added) is True
    assert bool(changed) is True
    assert bool(deleted) is True


def test_diff_str():
    info = FileInfo("a.txt", 3, "111")
    diff = SnapshotDiff((info,), (info, info), ())

    assert str(diff) == "added: 1, changed: 2, deleted: 0"
