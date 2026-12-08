from datetime import date
from pathlib import Path

from tracker.config import DATA_FILE, ENCODING


def parse_record(date_str, count_str):
    error_messages = {
        "date": f"Дата повинна мати формат РРРР-ММ-ДД, отримано: {date_str}",
        "future_date": f"Дата не може бути в майбутньому: {date_str}",
        "count": f"Кількість має бути невід'ємним числом, отримано: {count_str}",
    }
    try:
        shift_date = date.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError(error_messages["date"])

    today = date.today()
    if shift_date > today:
        raise ValueError(error_messages["future_date"])

    try:
        valid_number = int(count_str)
        if valid_number < 0:
            raise ValueError()
    except ValueError:
        raise ValueError(error_messages["count"])

    return shift_date, valid_number


def add_record(path, date_str, count):
    shift_date, valid_number = parse_record(date_str, count)

    Path(path).parent.mkdir(exist_ok=True)
    with open(path, "a", encoding=ENCODING) as file:
        file.write(f"{shift_date};{valid_number}\n")

    return shift_date, valid_number


def load_records(path):
    result = []

    try:
        with open(path, "r", encoding=ENCODING) as file:
            for line in file:
                try:
                    date_str, count_str = line.strip().split(";")
                    parsed_record = parse_record(date_str, count_str)
                except ValueError:
                    continue
                result.append(parsed_record)
    except FileNotFoundError:
        pass

    return result


if __name__ == "__main__":
    add_record(DATA_FILE, "2026-12-01", 5400)
    add_record(DATA_FILE, "2026-12-02", 3150)
    print(load_records(DATA_FILE))
