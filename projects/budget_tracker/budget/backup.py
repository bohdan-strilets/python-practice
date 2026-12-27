import zipfile
from datetime import datetime
from pathlib import Path

from budget.config import BACKUP_NAME_FORMAT
from budget.messages import BACKUP_MESSAGES
from budget.models import BackupError


def create_backup(source_dir: Path, backups_dir: Path) -> Path:
    paths = sorted(source_dir.glob("*.json"))

    if not paths:
        raise BackupError(BACKUP_MESSAGES["no_data"].format(value=source_dir))

    backups_dir.mkdir(exist_ok=True, parents=True)
    zip_path = backups_dir / datetime.now().strftime(BACKUP_NAME_FORMAT)

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            archive.write(path, arcname=path.name)

    return zip_path
