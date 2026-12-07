"""
Python Core — Робота з файлами, байти, кодування, pathlib, shutil
Практичні задачі на закріплення (5 задач)

Головні уроки теми:
  1. Файли — тільки через `with`, текст — завжди з явним `encoding`.
  2. `\\n` належить КІНЦЮ рядка. readline / readlines / for line in file
     віддають рядок разом з `\\n`.
  3. Курсор: після write він у кінці файлу -> read() поверне ''.
  4. Тиха втрата даних — найнебезпечніший клас багів:
     "w" замість "a", shutil.move поверх файлу, make_archive з тим самим
     ім'ям, errors="replace" при читанні-зміні-записі. Помилки немає,
     даних теж.
  5. try: тільки рядок, що реально може впасти. except: що робити, КОЛИ
     вже впало (не повторювати ту саму дію).
  6. EAFP («спробуй і оброби помилку») частіше, ніж LBYL («перевір, потім
     дій»): між перевіркою і дією файл можуть видалити.

Усі задачі запускаються з тимчасової папки (див. кінець файлу), щоб не
смітити в проєкті.
"""

import shutil
from datetime import date, datetime
from pathlib import Path

ENCODING = "utf-8"


# =============================================================================
# ЗАДАЧА 1. Спочатку передбач, потім перевір
# -----------------------------------------------------------------------------
# Теми: режими open, \n, курсор (seek / tell), bytes, with_suffix, bytearray
# =============================================================================


def run_task_1():
    # а)
    with open("a.txt", "w", encoding="utf-8") as f:
        f.write("one\ntwo\nthree")

    with open("a.txt", "a", encoding="utf-8") as f:
        f.write("four")

    with open("a.txt", encoding="utf-8") as f:
        print(f.readlines())
    # ['one\n', 'two\n', 'threefour']
    # \n — у кінці рядка, не на початку наступного;
    # "a" дописує рівно те, що дали -> four приклеївся до three

    # б)
    with open("a.txt", "w+", encoding="utf-8") as f:
        f.write("hello")
        print(repr(f.read()))  # ''  — курсор після write у кінці файлу
        f.seek(0)
        print(f.read(3), f.tell())  # hel 3  — read(3) = 3 символи

    # в)
    text = "Привіт"
    data = text.encode()
    print(len(text), len(data))  # 6 12  — кирилиця в UTF-8 займає 2 байти
    print(data[0])  # 208  — індекс у bytes дає int 0..255, а не символ

    # г)
    p = Path("docs/report.txt")
    q = p.with_suffix(".md")
    print(p.name, q.name, q.parent)  # report.txt report.md docs
    # .name — разом із розширенням. Файл report.md на диску НЕ з'явиться:
    # with_suffix лише створює новий об'єкт Path у пам'яті

    # ґ)
    ba = bytearray(b"cat")
    ba[0] = ord("b")
    print(ba)  # bytearray(b'bat')  — всередині число 98, друкується як байт
    # ba[1] = "u"  -> TypeError: елемент bytearray — тільки int 0..255


# Мої відповіді до запуску: правильно г) (файл не з'явиться) і ґ) (ord дає
# число). Розбіжності — \n на початку рядків, курсор після write, read(3) ->
# 'hell', .name без розширення, TypeError у ґ) не передбачено.


# =============================================================================
# ЗАДАЧА 2. Журнал змін
# -----------------------------------------------------------------------------
# Теми: режим "a", обробка битих рядків, try/except, EAFP, __name__
# Файл shifts.txt, один запис на рядок: 2026-12-01;1450
#   add_record(path, date_str, count) — дописує запис
#   load_records(path) -> [(date, int)], биті та порожні рядки пропускає,
#                        нема файлу -> []
#   total(records) -> сума
# =============================================================================

SHIFT_STATS_PATH = "shifts.txt"


def add_record(path, date_str, count):
    with open(path, "a", encoding=ENCODING) as file:
        file.write(f"{date_str};{count}\n")


def load_records(path):
    result = []

    try:
        with open(path, "r", encoding=ENCODING) as file:
            for line in file:
                try:
                    date_str, number = line.strip().split(";")
                    parse_date = date.strptime(date_str, "%Y-%m-%d")
                    valid_number = int(number)
                except ValueError:
                    continue
                if valid_number < 0:
                    continue
                result.append((parse_date, valid_number))
    except FileNotFoundError:
        pass

    return result


def total(records):
    return sum(number for _, number in records)


def run_task_2():
    if not Path(SHIFT_STATS_PATH).is_file():
        add_record(SHIFT_STATS_PATH, "2026-12-01", 1450)
        add_record(SHIFT_STATS_PATH, "2026-12-02", 1720)
        add_record(SHIFT_STATS_PATH, "2026-12-03", 980)

    # биті й порожній рядки я дописував у файл вручну — тут для відтворення
    with open(SHIFT_STATS_PATH, "a", encoding=ENCODING) as file:
        file.write("\nabc\n2026-12-04;\n2026-12-05;сто\n2026-12-05;100;200\n")
        file.write("2026-13-45;100\n2026-12-06;-300\n")

    records = load_records(SHIFT_STATS_PATH)
    total_records = total(records)

    print(records)
    # [(datetime.date(2026, 12, 1), 1450), (datetime.date(2026, 12, 2), 1720),
    #  (datetime.date(2026, 12, 3), 980)]
    print(total_records)  # 4150
    print(load_records("no_such_file.txt"))  # []


# Що виправляли по ходу:
# - нема файлу -> FileNotFoundError; спершу is_file() (LBYL), потім
#   try/except навколо open (EAFP): між перевіркою і open файл можуть
#   видалити
# - isdigit() -> try: int(...) except ValueError ("²".isdigit() брешe)
# - у except повторно викликав int(number) -> знову ValueError, і програма
#   падала; except = що робити, КОЛИ вже впало -> continue
# - append стояв у try; у try — тільки те, що може впасти
# - date_str, *rest -> рівно дві змінні: "a;b;c" і "abc" теж дають
#   ValueError, тож rest[0] if rest else None і if not number зникли
# - від'ємна кількість відсіюється; дата перевіряється через strptime у
#   тому ж try (той самий ValueError)
# - total: цикл з += -> sum(number for _, number in records)
# - тестові виклики були закоментовані на верхньому рівні -> main() +
#   if __name__ == "__main__"; MAIN_NAME = "__main__" прибрано: ідіому
#   не ховають за константою
# - return в except, а нижче той самий return -> pass
# - назви: data_str -> date_str, formatted_line -> cleaned_line,
#   PATH -> SHIFT_STATS_PATH (PATH — системна змінна оточення)
#
# Подвійний запуск: "a" дописує записи вдруге. Сам режим "a" не баг —
# журнал і має дописувати. Тестові дані додаються тільки, якщо файлу ще
# немає: так справжні дані ніколи не зітруться.
#
# Об'єкт date замість рядка: дати можна порівнювати, сортувати, віднімати.
#
# TODO:
# - parse_date -> shift_date (змінна — результат, не дія)
# - date.strptime є тільки з Python 3.14; на старіших версіях —
#   datetime.strptime(...).date()


# =============================================================================
# ЗАДАЧА 3. Розбирач папки
# -----------------------------------------------------------------------------
# Теми: iterdir, is_dir, suffix / stem / name, mkdir, shutil.move, stat,
#       dict.get / setdefault
# create_test_folder(path) — тестова папка з 7 файлами
# organize(path) — розкладає файли у images / documents / other,
#                  повертає {категорія: {"count": .., "bytes": ..}}
# =============================================================================

DOWNLOADS_PATH = "sandbox/downloads"
CATEGORIES = {
    ".jpg": "images",
    ".png": "images",
    ".pdf": "documents",
    ".txt": "documents",
    ".csv": "documents",
}


def create_test_folder(path):
    file_names = (
        "photo.jpg",
        "scan.PNG",
        "report.pdf",
        "notes.txt",
        "data.csv",
        "song.mp3",
        "README",
    )

    root_path = Path(path)
    root_path.mkdir(parents=True, exist_ok=True)

    for name in file_names:
        (root_path / name).write_text(name)


def organize(path):
    root_path = Path(path)
    stats = {}

    for file_path in root_path.iterdir():
        if file_path.is_dir():
            continue
        suffix = file_path.suffix.lower()
        target_category = CATEGORIES.get(suffix, "other")

        category_folder = root_path / target_category
        category_folder.mkdir(exist_ok=True)
        destination = category_folder / file_path.name

        name_index = 1
        file_name = file_path.stem
        while destination.is_file():
            new_name = f"{file_name} ({name_index}){file_path.suffix}"
            destination = category_folder / new_name
            name_index += 1

        shutil.move(file_path, destination)

        category_stat = stats.setdefault(target_category, {"count": 0, "bytes": 0})
        category_stat["count"] += 1
        category_stat["bytes"] += destination.stat().st_size

    return stats


def run_task_3():
    for _ in range(2):  # другий запуск — перевірка конфлікту імен
        create_test_folder(DOWNLOADS_PATH)
        stats = organize(DOWNLOADS_PATH)

        for name, stat in stats.items():
            print(f"{name + ':':<15} {stat['count']} файли, {stat['bytes']} байтів")
    # images:         2 файли, 17 байтів
    # documents:      3 файли, 27 байтів
    # other:          2 файли, 14 байтів
    # (порядок категорій залежить від iterdir())

    print(sorted(p.name for p in Path(DOWNLOADS_PATH, "documents").iterdir()))
    # ['data (1).csv', 'data.csv', 'notes (1).txt', 'notes.txt',
    #  'report (1).pdf', 'report.pdf']


# Що виправляли по ходу:
# - Path.mkdir(self=ready_path, ...) -> ready_path.mkdir(...): об'єкт сам
#   передається як self
# - без exist_ok=True другий запуск падав з FileExistsError
# - for file in ...: with open(...) as file — одне ім'я для двох речей
# - словник категорій: розширення -> категорія (один пошук за ключем),
#   .lower() перед пошуком, .get(..., "other") для решти
# - спершу dry run (тільки print, куди поїде файл), потім перенесення
# - root_path / file_name -> file_path напряму
# - shutil.move поверх однойменного файлу МОВЧКИ його перезаписував ->
#   while destination.is_file(): name (1).ext, name (2).ext ...
#   index і stem — ДО циклу (інакше index скидався, а виходило
#   "report (1) (1).pdf"); розширення — оригінальне, не lower()
# - stats[cat] = {"count": 0 + 1, ...} перезаписував категорію ->
#   setdefault + +=
# - розмір — після move і з destination: file_path на той момент уже не існує
#
# Відповіді:
# 1. Розкладена папка без нових файлів: organize нічого не робить — у
#    корені тільки підпапки, а is_dir() їх пропускає. Копії з (1), (2)
#    з'являються, бо main щоразу створює нові файли в корені.
# 2. scan.PNG -> images: .lower() перед пошуком у словнику; ord("P") = 80,
#    ord("p") = 112, тож ".PNG" і ".png" — різні ключі.
# 3. Однойменний файл: до виправлення — тихо перезаписувався, тепер —
#    лишається, а новий отримує (1).
#
# TODO:
# - iterdir() перебирається, поки папка змінюється (файли виносяться,
#   підпапки створюються) -> спершу list(root_path.iterdir())
# - file_name -> stem / base_name: там ім'я без розширення


# =============================================================================
# ЗАДАЧА 4. Кодування
# -----------------------------------------------------------------------------
# Теми: bytes vs str, utf-8 vs cp1251, UnicodeDecodeError, errors="replace",
#       raise, casefold
# =============================================================================

ENCODINGS = ("utf-8", "cp1251")


def read_text_any(path):
    for encoding in ENCODINGS:
        try:
            with open(path, "r", encoding=encoding) as file:
                text = file.read()
                return (text, encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError(f"не вдалось розкодувати файл {path} за допомогою {ENCODINGS}")


def same_word(a, b):
    return a.casefold() == b.casefold()


def run_task_4():
    # а) Експеримент
    with open("win.txt", "w", encoding="cp1251") as file:
        file.write("Привіт, світ!")

    with open("utf.txt", "w", encoding="utf-8") as file:
        file.write("Привіт, світ!")

    with open("win.txt", "rb") as file:
        text = file.read()
        print(text)  # b'\xcf\xf0\xe8\xe2\xb3\xf2, \xf1\xe2\xb3\xf2!'
        print(len(text))  # 13

    with open("utf.txt", "rb") as file:
        text = file.read()
        print(len(text))  # 23

    # cp1251 — 1 байт на символ: 13 символів = 13 байтів.
    # utf-8 — змінна довжина: 10 кириличних літер × 2 + ", " і "!" × 1 = 23.
    # В UTF-8 len(рядок) і розмір файлу для кирилиці НЕ збігаються.
    #
    # open("win.txt", "rb", encoding="utf-8")
    #   -> ValueError: binary mode doesn't take an encoding argument
    #   (bytes не декодують, тож кодування в "rb" не має сенсу)
    #
    # open("win.txt", "r", encoding="utf-8").read()
    #   -> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xcf in
    #      position 0: invalid continuation byte
    #   0xcf — це 'П' у cp1251; для UTF-8 це початок двобайтового символу,
    #   а наступний байт не підходить як продовження.

    # б) read_text_any
    print(read_text_any("utf.txt"))  # ('Привіт, світ!', 'utf-8')
    print(read_text_any("win.txt"))  # ('Привіт, світ!', 'cp1251')

    Path("bad.bin").write_bytes(bytes([0x98, 0xFF]))  # 0x98 у cp1251 — нічого
    try:
        read_text_any("bad.bin")
    except ValueError as error:
        print(error)
    # не вдалось розкодувати файл bad.bin за допомогою ('utf-8', 'cp1251')

    # в) errors="replace"
    print(Path("win.txt").read_text(encoding="utf-8", errors="replace"))
    # �����, ���!  — ASCII (кома, пробіл, !) однаковий в обох кодуваннях,
    # нерозпізнані байти -> � (U+FFFD); свій символ тут не обрати

    # г) casefold
    print(same_word("Python", "PYTHON"))  # True
    print(same_word("straße", "STRASSE"))  # True
    # з lower(): False — "straße".lower() лишає ß; casefold() дає "strasse"


# Що виправляли по ходу:
# - read_text_any: print замість return -> None; цикл не зупинявся після
#   успіху і "читав" файл ще двома кодуваннями -> return у try
# - "ups error" у except прибрано: невдача одного кодування — норма
# - після циклу функція мовчки повертала None -> raise ValueError з
#   ім'ям файлу і списком кодувань; спершу в повідомленні стояв file
#   (файловий об'єкт, «протік» з with) замість path
# - bad.bin спершу містив ТЕКСТ "0x98, 0xff" -> write_bytes(bytes([...]))
# - same_word: два print для експерименту -> return одного порівняння
#
# Порядок кодувань важливий: utf-8 строгий — першим; cp1251 «з'їдає» майже
# будь-які байти (utf.txt як cp1251 -> РџСЂРёРІС–С‚); latin-1 декодує
# будь-що — тільки останнім і свідомо (з ним функція не падає, але може
# повернути сміття).
#
# errors="replace": доречно, щоб переглянути лог і не впасти на битому
# рядку; небезпечно, якщо файл читають, змінюють і записують назад —
# оригінальні байти втрачено назавжди.
#
# TODO:
# - text для результату "rb" -> data / raw: там bytes, не текст


# =============================================================================
# ЗАДАЧА 5. Резервна копія
# -----------------------------------------------------------------------------
# Теми: shutil.make_archive / unpack_archive, strftime, stat
# backup(source, backup_dir) -> шлях до zip з датою й часом в імені
# restore(archive, destination)
# =============================================================================


def backup(source, backup_dir):
    formatted_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    archive_name = f"{Path(source).name}_{formatted_now}"
    backup_folder = Path(backup_dir)
    backup_folder.mkdir(parents=True, exist_ok=True)
    backup_path = backup_folder / archive_name
    return shutil.make_archive(str(backup_path), "zip", source)


def restore(archive, destination):
    shutil.unpack_archive(archive, destination)


def run_task_5():
    archive = backup("sandbox/downloads", "backups")
    archive_size = Path(archive).stat().st_size

    restore(archive, "sandbox/restored")
    print(f"{archive} - {archive_size} байт")
    # .../backups/downloads_2026-12-07_15-22-35.zip - 2016 байт

    print(sorted(p.name for p in Path("sandbox/restored").iterdir()))
    # ['documents', 'images', 'other']  — без обгортки downloads/


# Що виправляли по ходу:
# - mkdir() повертає None -> backup_folder був None
# - archive_name обчислено, але не використано; функція нічого не
#   повертала -> return make_archive(...) (вона повертає шлях до архіву)
# - Path(backup_dir / archive_name): рядок / рядок -> TypeError
# - mkdir створював папку з ім'ям архіву. Два різні шляхи: папка бекапів
#   («полиця», її створюємо) і база імені архіву без .zip («коробка», її
#   передаємо в make_archive)
# - Pylance: Path не підходить під base_name: str -> str(backup_path).
#   Це попередження редактора про типи, а не помилка запуску
# - restore у sandbox/downloads розпаковував поверх оригіналу ->
#   sandbox/restored; return None з restore прибрано; "zip" не обов'язковий
# - .stem -> .name для папки (my.data -> my)
#
# Відповіді:
# 1. Два бекапи за одну хвилину -> однакове ім'я -> make_archive мовчки
#    перезаписує перший. Додано секунди; конфлікт можливий лише в межах
#    однієї секунди.
# 2. root_dir=source -> в архіві вміст папки, без обгортки downloads/
#    (обгортку дає base_dir).
#
# TODO:
# - ⭐ перевірка копії: кількість файлів і сума розмірів у downloads і
#   restored з урахуванням підпапок (Path.rglob)
# - ⭐ (1), (2) для архіву, як у задачі 3 (перевіряти шлях З .zip)


# =============================================================================
# Запуск усіх задач у тимчасовій папці
# =============================================================================

if __name__ == "__main__":
    import os
    import tempfile

    with tempfile.TemporaryDirectory() as work_dir:
        os.chdir(work_dir)
        for number, task in enumerate(
            (run_task_1, run_task_2, run_task_3, run_task_4, run_task_5), 1
        ):
            print(f"\n--- Задача {number} ---")
            task()
