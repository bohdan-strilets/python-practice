import hashlib
from dataclasses import dataclass
from pathlib import Path

from snapshot.config import CHUNK_SIZE

# =============== Helpers


def hash_file(path: Path) -> str:
    hasher = hashlib.sha256()

    with open(path, mode="rb") as file:
        for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
            hasher.update(chunk)

    return hasher.hexdigest()


# =============== Exceptions


class SnapshotError(Exception):
    pass


class SnapshotNotFoundError(SnapshotError):
    pass


class SnapshotDamagedError(SnapshotError):
    pass


# =============== Model


@dataclass(frozen=True)
class FileInfo:
    path: str
    size: int
    digest: str

    @classmethod
    def from_path(cls, path: Path, root: Path) -> "FileInfo":
        try:
            relative = path.relative_to(root)
        except ValueError:
            raise ValueError(f"File is outside the folder: {path}") from None

        size = path.stat().st_size
        digest = hash_file(path)

        return cls(relative.as_posix(), size, digest)

    def __str__(self) -> str:
        return f"{self.path} ({self.size} B)"


@dataclass(frozen=True)
class SnapshotDiff:
    added: tuple[FileInfo, ...]
    changed: tuple[FileInfo, ...]
    deleted: tuple[FileInfo, ...]

    def __bool__(self) -> bool:
        return any((self.changed, self.deleted, self.added))

    def __str__(self) -> str:
        return f"added: {len(self.added)}, changed: {len(self.changed)}, deleted: {len(self.deleted)}"
