from pathlib import Path

CHUNK_SIZE = 65536
IGNORED_DIRS = frozenset({".git", ".venv", "__pycache__"})
ENCODING = "utf-8"
JSON_INDENT = 2
ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
