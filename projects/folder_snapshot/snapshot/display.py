from collections.abc import Iterator

from snapshot.models import SnapshotDiff


def diff_lines(diff: SnapshotDiff) -> Iterator[str]:
    if not diff:
        yield "No changes"
        return

    for info in diff.added:
        yield f"+ {info}"
    for info in diff.changed:
        yield f"~ {info}"
    for info in diff.deleted:
        yield f"- {info}"

    yield str(diff)
