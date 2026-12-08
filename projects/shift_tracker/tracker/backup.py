import shutil
from datetime import datetime
from pathlib import Path


def backup(source, backup_dir):
    formatted_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    archive_name = f"{Path(source).name}_{formatted_now}"
    backup_folder = Path(backup_dir)
    backup_folder.mkdir(parents=True, exist_ok=True)
    backup_path = backup_folder / archive_name
    return shutil.make_archive(str(backup_path), "zip", source)
