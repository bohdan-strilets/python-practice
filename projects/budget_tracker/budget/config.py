from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

# =============== Decimal


MONEY_STEP = Decimal("0.01")
PERCENT_STEP = Decimal("0.1")
DECIMAL_ROUNDING = ROUND_HALF_UP


# =============== Limits


LIMIT_WARNING_PERCENT = Decimal(80)
LIMIT_EXCEEDED_PERCENT = Decimal(100)


# =============== Import


FILE_ENCODING = "utf-8"
STATEMENT_DATE_FORMAT = "%Y-%m-%d"


# =============== Storage


JSON_INDENT = 2
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
TRANSACTIONS_PATH = DATA_DIR / "transactions.json"
LIMITS_PATH = DATA_DIR / "limits.json"


# =============== Export


CSV_ENCODING = "utf-8-sig"
CSV_DELIMITER = ";"
EXPORT_FIELDS: tuple[str, ...] = (
    "amount",
    "type",
    "category",
    "date",
    "description",
)
EXPORT_FILE_NAME = "transactions"
EXPORTS_DIR = ROOT_DIR / "exports"


# =============== CLI


CLI_DATE_FORMAT = "%Y-%m-%d"
CLI_MONTH_FORMAT = "%Y-%m"


# =============== Backup


BACKUPS_DIR = ROOT_DIR / "backups"
BACKUP_NAME_FORMAT = "backup_%Y-%m-%d_%H-%M-%S.zip"
