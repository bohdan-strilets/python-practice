from pathlib import Path

import pytest

from snapshot.collection import Snapshot
from snapshot.models import FileInfo

# =============== Samples


@pytest.fixture
def sample_snapshot() -> Snapshot:
    return Snapshot(
        [
            FileInfo("a.txt", 5, "abc"),
            FileInfo("docs/b.txt", 7, "def"),
        ]
    )


@pytest.fixture
def old_snapshot() -> Snapshot:
    return Snapshot(
        [
            FileInfo("a.txt", 3, "111"),
            FileInfo("b.txt", 3, "222"),
            FileInfo("c.txt", 3, "333"),
        ]
    )


@pytest.fixture
def new_snapshot() -> Snapshot:
    return Snapshot(
        [
            FileInfo("a.txt", 3, "111"),
            FileInfo("b.txt", 3, "999"),
            FileInfo("d.txt", 3, "444"),
        ]
    )


# =============== Snapshot


def test_len(sample_snapshot: Snapshot):
    assert len(Snapshot([])) == 0
    assert len(sample_snapshot) == 2


def test_contains(sample_snapshot: Snapshot):
    assert "docs/b.txt" in sample_snapshot
    assert "missing.txt" not in sample_snapshot


def test_getitem(sample_snapshot: Snapshot):
    assert sample_snapshot["a.txt"] == FileInfo("a.txt", 5, "abc")


def test_getitem_missing(sample_snapshot: Snapshot):
    with pytest.raises(KeyError):
        sample_snapshot["missing.txt"]


def test_iter(sample_snapshot: Snapshot):
    info_paths_a = [info.path for info in sample_snapshot]
    info_paths_b = [info.path for info in sample_snapshot]

    assert info_paths_a == ["a.txt", "docs/b.txt"]
    assert info_paths_b == ["a.txt", "docs/b.txt"]


# =============== Snapshot.from_folder


def test_from_folder(tmp_path: Path):
    file_a = tmp_path / "a.txt"
    file_a.write_bytes(b"hello")
    file_b = tmp_path / "docs" / "b.txt"
    file_b.parent.mkdir(exist_ok=True, parents=True)
    file_b.write_bytes(b"world!")

    snapshot = Snapshot.from_folder(tmp_path)
    assert [info.path for info in snapshot] == ["a.txt", "docs/b.txt"]
    assert snapshot["a.txt"].size == 5
    assert snapshot["docs/b.txt"].size == 6


def test_from_folder_custom_ignored(tmp_path: Path):
    file_a = tmp_path / "a.txt"
    file_a.write_bytes(b"hello")
    file_b = tmp_path / "build" / "b.txt"
    file_b.parent.mkdir(exist_ok=True, parents=True)
    file_b.write_bytes(b"world!")

    snapshot = Snapshot.from_folder(tmp_path, frozenset({"build"}))
    assert "a.txt" in snapshot
    assert "build/b.txt" not in snapshot


def test_from_folder_missing_root(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        Snapshot.from_folder(tmp_path / "missing")


# =============== SnapshotDiff


def test_sub(old_snapshot: Snapshot, new_snapshot: Snapshot):
    diff = new_snapshot - old_snapshot

    assert diff.added == (FileInfo("d.txt", 3, "444"),)
    assert diff.changed == (FileInfo("b.txt", 3, "999"),)
    assert diff.deleted == (FileInfo("c.txt", 3, "333"),)


def test_sub_reversed(old_snapshot: Snapshot, new_snapshot: Snapshot):
    diff = old_snapshot - new_snapshot

    assert diff.added == (FileInfo("c.txt", 3, "333"),)
    assert diff.changed == (FileInfo("b.txt", 3, "222"),)
    assert diff.deleted == (FileInfo("d.txt", 3, "444"),)


def test_sub_same(new_snapshot: Snapshot):
    diff = new_snapshot - new_snapshot

    assert diff.added == ()
    assert diff.changed == ()
    assert diff.deleted == ()


def test_sub_renamed():
    old_snapshot = Snapshot([FileInfo("a.txt", 3, "111")])
    new_snapshot = Snapshot([FileInfo("c.txt", 3, "111")])

    diff = new_snapshot - old_snapshot

    assert diff.added == (FileInfo("c.txt", 3, "111"),)
    assert diff.changed == ()
    assert diff.deleted == (FileInfo("a.txt", 3, "111"),)


def test_sub_wrong_type(new_snapshot: Snapshot):
    with pytest.raises(TypeError):
        new_snapshot - 5  # type: ignore
