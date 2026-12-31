from snapshot.display import diff_lines
from snapshot.models import FileInfo, SnapshotDiff


def test_diff_lines():
    diff = SnapshotDiff(
        added=(FileInfo("d.txt", 3, "444"),),
        changed=(FileInfo("b.txt", 3, "999"),),
        deleted=(FileInfo("c.txt", 3, "333"),),
    )

    assert list(diff_lines(diff)) == [
        "+ d.txt (3 B)",
        "~ b.txt (3 B)",
        "- c.txt (3 B)",
        "added: 1, changed: 1, deleted: 1",
    ]


def test_diff_lines_only_added():
    diff = SnapshotDiff(
        added=(FileInfo("d.txt", 3, "444"),),
        changed=(),
        deleted=(),
    )

    assert list(diff_lines(diff)) == [
        "+ d.txt (3 B)",
        "added: 1, changed: 0, deleted: 0",
    ]


def test_diff_lines_empty():
    diff = SnapshotDiff(added=(), changed=(), deleted=())
    assert list(diff_lines(diff)) == ["No changes"]
