import zipfile
from pathlib import Path

import pytest

from budget.backup import create_backup
from budget.models import BackupError


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    path = tmp_path / "data"
    path.mkdir()
    return path


@pytest.fixture
def backups_dir(tmp_path: Path) -> Path:
    return tmp_path / "backups"


def test_create_backup_archives_json_files(data_dir: Path, backups_dir: Path):
    (data_dir / "transactions.json").write_text("[]")
    (data_dir / "limits.json").write_text("{}")

    path = create_backup(data_dir, backups_dir)

    assert path.parent == backups_dir
    with zipfile.ZipFile(path) as archive:
        assert sorted(archive.namelist()) == ["limits.json", "transactions.json"]
        assert archive.read("transactions.json") == b"[]"


def test_create_backup_ignores_other_files(data_dir: Path, backups_dir: Path):
    (data_dir / "transactions.json").write_text("[]")
    (data_dir / "transactions.tmp").write_text("[]")

    path = create_backup(data_dir, backups_dir)

    with zipfile.ZipFile(path) as archive:
        assert archive.namelist() == ["transactions.json"]


def test_create_backup_empty_dir_raises(data_dir: Path, backups_dir: Path):
    with pytest.raises(BackupError):
        create_backup(data_dir, backups_dir)
    assert not backups_dir.exists()


def test_create_backup_missing_dir_raises(tmp_path: Path, backups_dir: Path):
    with pytest.raises(BackupError):
        create_backup(tmp_path / "missing", backups_dir)
