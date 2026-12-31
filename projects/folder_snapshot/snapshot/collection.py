from collections.abc import Iterable, Iterator
from pathlib import Path

from snapshot.config import IGNORED_DIRS
from snapshot.models import FileInfo, SnapshotDiff
from snapshot.scanner import iter_files


class Snapshot:
    def __init__(self, files: Iterable[FileInfo]) -> None:
        self._files = {info.path: info for info in files}

    def __len__(self) -> int:
        return len(self._files)

    def __contains__(self, path: object) -> bool:
        return path in self._files

    def __getitem__(self, path: str) -> FileInfo:
        return self._files[path]

    def __iter__(self) -> Iterator[FileInfo]:
        return iter(self._files.values())

    def __sub__(self, other: object) -> SnapshotDiff:
        if not isinstance(other, Snapshot):
            return NotImplemented

        added = (info for info in self if info.path not in other)
        changed = (
            new_info
            for new_info in self
            if new_info.path in other and other[new_info.path].digest != new_info.digest
        )
        deleted = (info for info in other if info.path not in self)

        return SnapshotDiff(tuple(added), tuple(changed), tuple(deleted))

    @classmethod
    def from_folder(
        cls,
        root: Path,
        ignored: frozenset[str] = IGNORED_DIRS,
    ) -> "Snapshot":
        gen = iter_files(root, ignored)
        return cls(FileInfo.from_path(path, root) for path in gen)
