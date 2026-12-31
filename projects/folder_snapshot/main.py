import sys
from pathlib import Path

from snapshot import (
    Snapshot,
    SnapshotError,
    diff_lines,
    load_snapshot,
    save_snapshot,
    snapshot_path,
)


def cmd_save(folder: Path) -> None:
    snapshot = Snapshot.from_folder(folder)
    save_snapshot(snapshot, snapshot_path(folder))
    print(f"Saved: {len(snapshot)} files")


def cmd_diff(folder: Path) -> None:
    old = load_snapshot(snapshot_path(folder))
    new = Snapshot.from_folder(folder)
    diff = new - old

    for line in diff_lines(diff):
        print(line)


COMMANDS = {"save": cmd_save, "diff": cmd_diff}


def main() -> None:
    def _exit():
        print("Usage: python main.py save|diff <folder>")
        sys.exit(1)

    if len(sys.argv) != 3:
        _exit()

    command = sys.argv[1]

    if command not in COMMANDS:
        _exit()

    folder = Path(sys.argv[2])
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        sys.exit(1)

    try:
        COMMANDS[command](folder)
    except (SnapshotError, OSError) as error:
        print(error)
        sys.exit(1)


if __name__ == "__main__":
    main()
