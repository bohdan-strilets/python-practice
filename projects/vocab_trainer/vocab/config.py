from pathlib import Path

ROOT_PATH = Path(__file__).parent.parent
DATA_FILE = ROOT_PATH / "data" / "words.txt"
BACKUP_DIR = ROOT_PATH / "data" / "backups"

ENCODING = "utf-8"

INTERVALS = {1: 1, 2: 2, 3: 4, 4: 7, 5: 14}
START_LEVEL = min(INTERVALS)
MAX_LEVEL = max(INTERVALS)

DEFAULT_LIMIT = 10
