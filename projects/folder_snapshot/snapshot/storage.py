import hashlib
import json
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from typing import TextIO

from snapshot.collection import Snapshot
from snapshot.config import DATA_DIR, ENCODING, JSON_INDENT
from snapshot.models import FileInfo, SnapshotDamagedError, SnapshotNotFoundError

# =============== Write


@contextmanager
def atomic_write(path: Path) -> Iterator[TextIO]:
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp_file = path.with_name(f"{path.name}.tmp")

    try:
        with open(tmp_file, mode="w", encoding=ENCODING) as file:
            yield file
        tmp_file.replace(path)
    except Exception:
        tmp_file.unlink(missing_ok=True)
        raise


# =============== Save


def save_snapshot(snapshot: Snapshot, path: Path) -> None:
    file_dicts = [asdict(info) for info in snapshot]

    with atomic_write(path) as file:
        json.dump(file_dicts, file, ensure_ascii=False, indent=JSON_INDENT)


# =============== Load


def load_snapshot(path: Path) -> Snapshot:
    try:
        with open(path, encoding=ENCODING) as file:
            data = json.load(file)
    except FileNotFoundError:
        raise SnapshotNotFoundError(f"Snapshot not found: {path}") from None
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise SnapshotDamagedError(f"Snapshot is damaged: {path}") from error

    if not isinstance(data, list):
        raise SnapshotDamagedError(f"Snapshot is damaged: {path}")

    try:
        files = [FileInfo(**item) for item in data]
        return Snapshot(files)
    except TypeError as error:
        raise SnapshotDamagedError(f"Snapshot is damaged: {path}") from error


# =============== Path


def snapshot_path(folder: Path, data_dir: Path = DATA_DIR) -> Path:
    full_path = folder.resolve()
    path_bytes = full_path.as_posix().encode(ENCODING)
    hashed = hashlib.sha256(path_bytes).hexdigest()[:8]
    return data_dir / f"{full_path.name}-{hashed}.json"
