"""
Python Core — серіалізація (JSON, CSV, pickle) та копіювання об'єктів
Наскрізний приклад «Журнал обслуговування авто» (4 задачі)

Головні уроки теми:
  1. json.dumps повертає str, pickle.dumps — bytes. Для pickle файл
     відкриваємо у "wb" / "rb" і БЕЗ encoding.
  2. JSON не знає date і Decimal (TypeError), кортеж стає списком, а ключі
     словника — рядками. Гроші зберігаємо рядком: float неточний.
  3. З CSV усе приходить рядками. dataclass типи не перевіряє, тож
     забуте int() не дасть помилки одразу, вона вилізе пізніше.
  4. Decimal("abc") -> InvalidOperation, і це НЕ ValueError.
  5. Файлу немає -> порожній журнал. Файл пошкоджений -> виняток, файл не
     чіпаємо: перезапис порожнім знищив би дані.
  6. state = self.__dict__ — друге ім'я того самого словника, del зламає
     живий об'єкт. У __getstate__ потрібна копія: self.__dict__.copy().
  7. pickle.load не викликає __init__: прибране в __getstate__
     відновлюємо в __setstate__.
  8. Чужий pickle не відкриваємо: під час load може виконатися код.
  9. Поверхнева копія — новий список, але ті самі об'єкти в ньому.
     deepcopy копіює все, memo треба передавати далі.

Усі задачі запускаються з тимчасової папки (див. кінець файлу), щоб не
смітити в проєкті.
"""

from __future__ import annotations

import copy
import csv
import json
import os
import pickle
import tempfile
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

ENCODING = "utf-8"


@dataclass
class ServiceRecord:
    day: date
    work: str
    cost: Decimal
    mileage: int


def make_records() -> list[ServiceRecord]:
    return [
        ServiceRecord(
            date(2026, 3, 14),
            "Заміна мастила, фільтр",
            Decimal("450.50"),
            182000,
        ),
        ServiceRecord(
            date(2026, 9, 2),
            "Гальмівні колодки",
            Decimal("620.00"),
            191500,
        ),
    ]


# =============================================================================
# ЗАДАЧА 1. Журнал у JSON
# -----------------------------------------------------------------------------
# Теми: json.dump / json.load, ensure_ascii, isoformat, свій виняток
#   save_json(path, records) — список записів у файл
#   load_json(path) — назад у ServiceRecord; нема файлу -> [],
#                     пошкоджений JSON -> JournalError
# =============================================================================


class JournalError(Exception):
    pass


def record_to_dict(record: ServiceRecord) -> dict:
    return {
        "day": record.day.isoformat(),
        "work": record.work,
        "cost": str(record.cost),
        "mileage": record.mileage,
    }


def record_from_dict(data: dict) -> ServiceRecord:
    return ServiceRecord(
        day=date.fromisoformat(data["day"]),
        work=data["work"],
        cost=Decimal(data["cost"]),
        mileage=data["mileage"],
    )


def save_json(path: Path, records: list[ServiceRecord]) -> None:
    for_save = [record_to_dict(record) for record in records]

    with open(path, mode="w", encoding=ENCODING) as file:
        json.dump(for_save, file, ensure_ascii=False, indent=2)


def load_json(path: Path) -> list[ServiceRecord]:
    try:
        with open(path, encoding=ENCODING) as file:
            data = json.load(file)
            return [record_from_dict(record) for record in data]
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        raise JournalError(f"Файл журналу пошкоджено: {path}") from None


def run_task_1():
    records = make_records()
    path = Path("journal.json")

    # record_to_dict
    oil = record_to_dict(records[0])
    assert oil == {
        "day": "2026-03-14",
        "work": "Заміна мастила, фільтр",
        "cost": "450.50",
        "mileage": 182000,
    }

    # record_from_dict
    restored = record_from_dict(oil)
    assert restored == records[0]
    assert isinstance(restored.day, date)
    assert isinstance(restored.cost, Decimal)

    # файлу ще немає
    assert load_json(path) == []

    # зберегли і прочитали
    save_json(path, records)
    assert load_json(path) == records

    # кирилиця і відступи
    text = path.read_text(encoding=ENCODING)
    assert "Гальмівні колодки" in text
    assert '\n  {\n    "day": "2026-03-14"' in text

    # пошкоджений файл: помилка, вміст не змінився
    path.write_text("{зламано", encoding=ENCODING)
    try:
        load_json(path)
    except JournalError as error:
        assert str(error) == "Файл журналу пошкоджено: journal.json"
    else:
        raise AssertionError("load_json must raise JournalError")
    assert path.read_text(encoding=ENCODING) == "{зламано"

    print("Task 1: OK")


# Що виправляли по ходу:
# - вкладений try -> один try із двома except
# - from None: у traceback лишається тільки JournalError


# =============================================================================
# ЗАДАЧА 2. Журнал у CSV
# -----------------------------------------------------------------------------
# Теми: csv.DictWriter, csv.DictReader, newline="", лапки навколо коми
#   save_csv(path, records) — заголовок і рядки
#   load_csv(path) — погані дані -> JournalError з номером рядка у файлі
# =============================================================================


CSV_FIELDS = ["day", "work", "cost", "mileage"]


def record_from_row(row: dict) -> ServiceRecord:
    formatted = {**row, "mileage": int(row["mileage"])}
    return record_from_dict(formatted)


def save_csv(path: Path, records: list[ServiceRecord]) -> None:
    with open(path, mode="w", encoding=ENCODING, newline="") as file:
        writer = csv.DictWriter(file, CSV_FIELDS)
        writer.writeheader()
        for record in records:
            writer.writerow(record_to_dict(record))


def load_csv(path: Path) -> list[ServiceRecord]:
    try:
        with open(path, encoding=ENCODING, newline="") as file:
            reader = csv.DictReader(file)
            result = []
            for index, row in enumerate(reader, start=2):
                try:
                    result.append(record_from_row(row))
                except (ValueError, InvalidOperation):
                    raise JournalError(f"Рядок {index}: некоректні дані") from None
            return result
    except FileNotFoundError:
        return []


def run_task_2():
    records = make_records()
    path = Path("journal.csv")

    # record_from_row
    row = {
        "day": "2026-09-02",
        "work": "Гальмівні колодки",
        "cost": "620.00",
        "mileage": "191500",
    }
    record = record_from_row(row)
    assert record == records[1]
    assert isinstance(record.mileage, int)
    assert row["mileage"] == "191500"  # вхідний словник не змінився

    # файлу ще немає
    assert load_csv(path) == []

    # зберегли і прочитали
    save_csv(path, records)
    assert load_csv(path) == records

    # заголовок, лапки навколо тексту з комою, кінці рядків
    lines = path.read_text(encoding=ENCODING).splitlines()
    assert lines[0] == "day,work,cost,mileage"
    assert lines[1] == '2026-03-14,"Заміна мастила, фільтр",450.50,182000'
    assert path.read_bytes().count(b"\r\n") == 3
    assert b"\r\r\n" not in path.read_bytes()

    # порожній журнал: лише заголовок
    save_csv(path, [])
    assert path.read_text(encoding=ENCODING).strip() == "day,work,cost,mileage"
    assert load_csv(path) == []

    # погані дані у третьому рядку файлу
    header = "day,work,cost,mileage\n"
    good = "2026-03-14,Мастило,450.50,182000\n"
    for bad in (
        "2026-13-01,Колодки,620.00,191500\n",
        "2026-09-02,Колодки,abc,191500\n",
        "2026-09-02,Колодки,620.00,abc\n",
    ):
        path.write_text(header + good + bad, encoding=ENCODING)
        try:
            load_csv(path)
        except JournalError as error:
            assert str(error) == "Рядок 3: некоректні дані"
        else:
            raise AssertionError(f"load_csv must raise JournalError: {bad}")

    print("Task 2: OK")


# f"{day},{work},..." і split(",") поділили б «Заміна мастила, фільтр» навпіл:
# модуль csv сам ставить лапки під час запису.
#
# Що виправляли по ходу:
# - CSV_FIELDS був рядком "day, work, ...": DictWriter пройшов по ньому циклом
#   і отримав літери 'd', 'a', 'y' замість назв колонок -> ValueError


# =============================================================================
# ЗАДАЧА 3. Журнал у pickle
# -----------------------------------------------------------------------------
# Теми: pickle.dump / pickle.load, __getstate__, __setstate__, flush
#   Journal тримає відкритий лог-файл, який pickle зберегти не може
#   save_pickle(path, journal), load_pickle(path) -> Journal
# =============================================================================


class Journal:
    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.records = []
        self.log_file = open(self.log_path, mode="a", encoding=ENCODING)  # noqa: SIM115

    def add(self, record: ServiceRecord) -> None:
        self.records.append(record)
        self.log_file.write(f"Додано: {record.work}\n")
        self.log_file.flush()

    def close(self) -> None:
        self.log_file.close()

    def __getstate__(self) -> dict:
        state = self.__dict__.copy()
        del state["log_file"]
        return state

    def __setstate__(self, state: dict) -> None:
        self.__dict__ = state
        self.log_file = open(self.log_path, mode="a", encoding=ENCODING)  # noqa: SIM115


def save_pickle(path: Path, journal: Journal) -> None:
    with open(path, mode="wb") as file:
        pickle.dump(journal, file)


def load_pickle(path: Path) -> Journal:
    with open(path, mode="rb") as file:
        return pickle.load(file)


def run_task_3():
    oil, brakes = make_records()
    log_path = Path("journal.log")
    path = Path("journal.pickle")

    journal = Journal(log_path)
    loaded = None
    try:
        # add: запис у списку і рядок у лозі
        journal.add(oil)
        assert journal.records == [oil]
        assert log_path.read_text(encoding=ENCODING) == (
            "Додано: Заміна мастила, фільтр\n"
        )

        # __getstate__: без log_file, живий об'єкт не зіпсовано
        state = journal.__getstate__()
        assert state == {"log_path": log_path, "records": [oil]}
        assert journal.log_file.closed is False

        # після збереження журнал працює далі
        save_pickle(path, journal)
        journal.add(brakes)
        assert journal.records == [oil, brakes]

        # завантажили стан на момент збереження
        loaded = load_pickle(path)
        assert isinstance(loaded, Journal)
        assert loaded.records == [oil]
        assert loaded.log_file is not journal.log_file
        assert loaded.log_file.closed is False

        # завантажений журнал дописує в той самий лог, старе не стерто
        loaded.add(brakes)
        assert log_path.read_text(encoding=ENCODING).splitlines() == [
            "Додано: Заміна мастила, фільтр",
            "Додано: Гальмівні колодки",
            "Додано: Гальмівні колодки",
        ]
    finally:
        journal.close()
        if loaded is not None:
            loaded.close()

    assert journal.log_file.closed is True
    assert loaded.log_file.closed is True  # type: ignore

    print("Task 3: OK")


# Що виправляли по ходу:
# - encoding у режимі "wb" -> ValueError: байти не мають кодування
# - state["log_file"] у __setstate__ -> KeyError: ключ прибрано в __getstate__


# =============================================================================
# ЗАДАЧА 4. Копіювання авто
# -----------------------------------------------------------------------------
# Теми: __copy__, __deepcopy__, memo, посилання на важкі дані
#   copy.copy(car) — свій список, записи спільні
#   copy.deepcopy(car) — свої записи, manual спільний (лише читаємо)
# =============================================================================


class Car:
    def __init__(
        self,
        name: str,
        records: list[ServiceRecord],
        manual: list[str],
    ) -> None:
        self.name = name
        self.records = records
        self.manual = manual

    def __copy__(self) -> Car:
        return Car(self.name, copy.copy(self.records), self.manual)

    def __deepcopy__(self, memo: dict) -> Car:
        return Car(self.name, copy.deepcopy(self.records, memo), self.manual)


def run_task_4():
    new_cost = Decimal("999.00")

    # copy.copy: свій список, але ті самі записи
    car = Car("Peugeot", make_records(), ["Сторінка 1", "Сторінка 2"])
    shallow = copy.copy(car)
    assert isinstance(shallow, Car)
    assert shallow is not car
    assert shallow.name == "Peugeot"
    assert shallow.records is not car.records
    assert shallow.records[0] is car.records[0]
    assert shallow.manual is car.manual

    shallow.records.pop()
    assert len(shallow.records) == 1
    assert len(car.records) == 2

    shallow.records[0].cost = new_cost
    assert car.records[0].cost == new_cost  # запис спільний

    # copy.deepcopy: свій список і свої записи, manual спільний
    car = Car("Peugeot", make_records(), ["Сторінка 1", "Сторінка 2"])
    deep = copy.deepcopy(car)
    assert isinstance(deep, Car)
    assert deep.name == "Peugeot"
    assert deep.records == car.records
    assert deep.records is not car.records
    assert deep.records[0] is not car.records[0]
    assert deep.manual is car.manual

    deep.records[0].cost = new_cost
    assert car.records[0].cost == Decimal("450.50")  # оригінал цілий

    # memo: спільний список копіюється один раз
    car_copy, records_copy = copy.deepcopy([car, car.records])
    assert car_copy.records is records_copy  # pyright: ignore[reportAttributeAccessIssue]

    print("Task 4: OK")


# Якби memo не передати в deepcopy(self.records), остання перевірка впала б:
# спільний список скопіювався б двічі.


# =============================================================================
# Запуск усіх задач
# =============================================================================


if __name__ == "__main__":
    start_dir = os.getcwd()
    with tempfile.TemporaryDirectory() as temp_dir:
        os.chdir(temp_dir)
        try:
            run_task_1()
            run_task_2()
            run_task_3()
            run_task_4()
        finally:
            os.chdir(start_dir)
