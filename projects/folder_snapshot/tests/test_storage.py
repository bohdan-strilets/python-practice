import json
from pathlib import Path

import pytest

from snapshot.collection import Snapshot
from snapshot.config import ENCODING
from snapshot.models import FileInfo, SnapshotDamagedError, SnapshotNotFoundError
from snapshot.storage import atomic_write, load_snapshot, save_snapshot, snapshot_path

# =============== Samples


@pytest.fixture
def sample_snapshot() -> Snapshot:
    return Snapshot(
        [
            FileInfo("a.txt", 5, "abc"),
            FileInfo("docs/звіт.txt", 7, "def"),
        ]
    )


# =============== atomic_write


def test_atomic_write_creates_file(tmp_path: Path):
    path = tmp_path / "data.json"

    with atomic_write(path) as file:
        file.write("new")
        assert (tmp_path / "data.json.tmp").exists()

    assert path.read_text() == "new"
    assert list(tmp_path.iterdir()) == [path]


def test_atomic_write_replaces_old(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text("old")

    with atomic_write(path) as file:
        file.write("new")

    assert path.read_text() == "new"


def test_atomic_write_keeps_old_on_error(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text("old")

    with pytest.raises(ValueError), atomic_write(path) as file:
        file.write("half")
        raise ValueError()

    assert path.read_text() == "old"
    assert list(tmp_path.iterdir()) == [path]


def test_atomic_write_creates_parent(tmp_path: Path):
    path = tmp_path / "data" / "deep" / "data.json"
    with atomic_write(path) as file:
        file.write("new")
    assert path.read_text() == "new"


# =============== save_snapshot


def test_save_snapshot(tmp_path: Path, sample_snapshot: Snapshot):
    path = tmp_path / "data.json"
    save_snapshot(sample_snapshot, path)

    assert json.loads(path.read_text(encoding=ENCODING)) == [
        {"path": "a.txt", "size": 5, "digest": "abc"},
        {"path": "docs/звіт.txt", "size": 7, "digest": "def"},
    ]


def test_save_snapshot_empty(tmp_path: Path):
    path = tmp_path / "data.json"
    save_snapshot(Snapshot([]), path)

    assert json.loads(path.read_text(encoding=ENCODING)) == []


def test_save_snapshot_keeps_cyrillic(
    tmp_path: Path,
    sample_snapshot: Snapshot,
):
    path = tmp_path / "data.json"
    save_snapshot(sample_snapshot, path)

    assert "звіт" in path.read_text(encoding=ENCODING)


# =============== load_snapshot


def test_load_snapshot(tmp_path: Path, sample_snapshot: Snapshot):
    path = tmp_path / "data.json"
    save_snapshot(sample_snapshot, path)

    assert list(load_snapshot(path)) == list(sample_snapshot)


def test_load_snapshot_missing(tmp_path: Path):
    path = tmp_path / "data.json"
    with pytest.raises(SnapshotNotFoundError):
        load_snapshot(path)


def test_load_snapshot_not_json(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text("{abc")

    with pytest.raises(SnapshotDamagedError):
        load_snapshot(path)


def test_load_snapshot_wrong_encoding(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_bytes("звіт".encode("cp1251"))

    with pytest.raises(SnapshotDamagedError):
        load_snapshot(path)


def test_load_snapshot_not_list(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text('{"name": "Bohdan"}')

    with pytest.raises(SnapshotDamagedError):
        load_snapshot(path)


def test_load_snapshot_missing_field(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text('[{"path": "a.txt", "size": 5}]')

    with pytest.raises(SnapshotDamagedError):
        load_snapshot(path)


# =============== snapshot_path


def test_snapshot_path(tmp_path: Path):
    data_dir = tmp_path / "data"
    result = snapshot_path(tmp_path / "docs", data_dir)

    assert result.parent == data_dir
    assert result.name.startswith("docs-")
    assert result.suffix == ".json"


def test_snapshot_path_same_folder(tmp_path: Path):
    data_dir = tmp_path / "data"
    a = snapshot_path(tmp_path / "docs", data_dir)
    b = snapshot_path(tmp_path / "docs" / ".." / "docs", data_dir)

    assert a == b


def test_snapshot_path_different_folders(tmp_path: Path):
    data_dir = tmp_path / "data"
    a = snapshot_path(tmp_path / "work" / "docs", data_dir)
    b = snapshot_path(tmp_path / "photos" / "docs", data_dir)

    assert a != b
