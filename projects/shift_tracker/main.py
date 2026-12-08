import sys
from pathlib import Path

from tracker import (
    BACKUP_DIR,
    DATA_FILE,
    add_record,
    backup,
    console,
    format_date,
    format_number,
    last_days,
    load_records,
    show_records,
    show_stats,
)


def show_help(_):
    print("python main.py add 2026-12-08 4500    → додати зміну")
    print("python main.py list                   → таблиця всіх змін")
    print("python main.py list 7                 → таблиця за останні 7 днів")
    print("python main.py stats                  → статистика за весь час")
    print("python main.py stats 7                → статистика за 7 днів")
    print("python main.py backup                 → створити резервну копію")
    print("python main.py help                   → як користуватись")
    print("python main.py                        → те саме, що help")


def show_msg(msg, level="success"):
    if level == "error":
        console.print(f"[red]{msg}[/red]")
    else:
        console.print(f"[green]{msg}[/green]")


def parse_days(text):
    try:
        days = int(text)
        if days <= 0:
            raise ValueError
    except ValueError:
        show_msg(
            f"Кількість днів має бути додатним числом, отримано: {text}", level="error"
        )
        sys.exit(1)
    return days


def read_records(args):
    records = load_records(DATA_FILE)
    if args:
        days = parse_days(args[0])
        records = last_days(records, days)
    return records


def cmd_list(args):
    show_records(read_records(args))


def cmd_stats(args):
    show_stats(read_records(args))


def cmd_add(args):
    if len(args) != 2:
        show_msg(
            "Помилка вводу, команда має виглядати так: add 2026-12-08 4500",
            level="error",
        )
        sys.exit(1)

    try:
        shift_date, shift_count = add_record(DATA_FILE, args[0], args[1])
    except ValueError as error:
        show_msg(error, level="error")
        sys.exit(1)

    show_msg(f"Додано: {format_date(shift_date)} — {format_number(shift_count)}")


def cmd_backup(_):
    if not DATA_FILE.is_file():
        show_msg("Журнал порожній, архівувати нічого", level="error")
        sys.exit(1)

    data_dir = DATA_FILE.parent
    backup_path = backup(data_dir, BACKUP_DIR)
    backup_size = format_number(Path(backup_path).stat().st_size)
    show_msg(f"Архів створено: {backup_path} ({backup_size} байт)")


COMMANDS = {
    "help": show_help,
    "list": cmd_list,
    "stats": cmd_stats,
    "add": cmd_add,
    "backup": cmd_backup,
}


def main():
    cmd_name = sys.argv[1] if len(sys.argv) >= 2 else "help"
    cmd_args = sys.argv[2:]
    handler = COMMANDS.get(cmd_name)

    if handler:
        handler(cmd_args)
    else:
        show_msg(f"Невідома команда: {cmd_name}", level="error")
        show_help([])
        sys.exit(1)


if __name__ == "__main__":
    main()
