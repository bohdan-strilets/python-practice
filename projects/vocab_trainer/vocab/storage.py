import zipfile
from datetime import date
from pathlib import Path

from vocab.config import DATA_FILE, ENCODING, MAX_LEVEL, START_LEVEL
from vocab.text import is_valid_word, normalize, parse_translations

TRANSLATION_SEPARATOR = "/"
LINE_SEPARATOR = ";"
DATE_FORMAT = "%Y-%m-%d"


def parse_line(line: str) -> dict | None:
    try:
        word, translations, level, next_review = line.split(LINE_SEPARATOR)
        normalized_word = normalize(word)
        parsed_level = int(level)
        parsed_date = date.strptime(next_review, DATE_FORMAT)
        parsed_translations = parse_translations(translations)
        if (
            not (START_LEVEL <= parsed_level <= MAX_LEVEL)
            or not parsed_translations
            or not is_valid_word(normalized_word)
        ):
            raise ValueError
    except ValueError:
        return None

    return {
        "word": normalized_word,
        "translations": parsed_translations,
        "level": parsed_level,
        "next_review": parsed_date,
    }


def format_line(entry: dict) -> str:
    translation_str = TRANSLATION_SEPARATOR.join(sorted(entry["translations"]))
    line_parts = [
        entry["word"],
        translation_str,
        str(entry["level"]),
        entry["next_review"].strftime(DATE_FORMAT),
    ]
    return LINE_SEPARATOR.join(line_parts)


def load_words(path: Path) -> tuple[list[dict], list[int]]:
    valid_words = []
    index_corrupted_rows = []

    try:
        with open(path, encoding=ENCODING) as file:
            for index, line in enumerate(file, 1):
                cleaned_line = line.strip()
                if cleaned_line == "":
                    continue
                parsed_line = parse_line(cleaned_line)
                if parsed_line is not None:
                    valid_words.append(parsed_line)
                else:
                    index_corrupted_rows.append(index)
    except FileNotFoundError:
        return ([], [])
    return valid_words, index_corrupted_rows


def save_words(path: Path, words: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=ENCODING) as file:
        file.writelines(f"{format_line(word)}\n" for word in words)


def backup_words(path: Path, backup_dir: Path, today: date) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Файла не існує: {path}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    archive_path = backup_dir / f"words_{today}.zip"

    with zipfile.ZipFile(
        archive_path, "w", compression=zipfile.ZIP_DEFLATED
    ) as archive:
        archive.write(path, arcname=path.name)

    return archive_path


if __name__ == "__main__":
    run_entry = {
        "word": "run",
        "translations": {"бігти", "керувати"},
        "level": 3,
        "next_review": date(2026, 12, 14),
    }
    dog_entry = {
        "word": "dog",
        "translations": {"пес"},
        "level": 2,
        "next_review": date(2026, 12, 12),
    }

    # parse_line
    assert parse_line("run;бігти/керувати;3;2026-12-14") == run_entry
    assert parse_line("apple;яблуко;1") is None
    assert parse_line("apple;;1;2026-12-10") is None
    assert parse_line("apple;яблуко;x;2026-12-10") is None
    assert parse_line("apple;яблуко;9;2026-12-10") is None
    assert parse_line("apple;яблуко;1;2026-13-40") is None
    assert parse_line("apple;яблуко;фрукт;1;2026-12-10") is None
    assert parse_line("app1e;яблуко;1;2026-12-10") is None

    # format_line + round-trip
    assert format_line(run_entry) == "run;бігти/керувати;3;2026-12-14"
    assert parse_line(format_line(run_entry)) == run_entry
    assert parse_line(format_line(dog_entry)) == dog_entry

    # save_words -> load_words (папки ще немає, save_words має її створити)
    test_dir = DATA_FILE.parent / "test_tmp"
    test_file = test_dir / "test_words.txt"

    save_words(test_file, [run_entry, dog_entry])
    assert load_words(test_file) == ([run_entry, dog_entry], [])

    # сирий файл з битими і порожнім рядком
    raw_lines = [
        "run;бігти/керувати;3;2026-12-14",
        "apple;яблуко;1",
        "",
        "cat;кіт;x;2026-12-10",
        "dog;пес;2;2026-12-12",
        "apple;яблуко;фрукт;1;2026-12-10",
    ]
    test_file.write_text("\n".join(raw_lines), encoding=ENCODING)
    words, bad_lines = load_words(test_file)
    assert words == [run_entry, dog_entry]
    assert bad_lines == [2, 4, 6]

    # неіснуючий файл
    assert load_words(test_dir / "missing.txt") == ([], [])

    # backup_words
    save_words(test_file, [run_entry, dog_entry])
    backup_dir = test_dir / "backups"
    zip_path = backup_words(test_file, backup_dir, date(2026, 12, 14))

    assert zip_path == backup_dir / "words_2026-12-14.zip"
    assert zip_path.exists()
    with zipfile.ZipFile(zip_path) as archive:
        assert archive.namelist() == ["test_words.txt"]
        content = archive.read("test_words.txt").decode(ENCODING)
    assert content == test_file.read_text(encoding=ENCODING)

    try:
        backup_words(test_dir / "missing.txt", backup_dir, date(2026, 12, 14))
        assert False, "мав бути FileNotFoundError"
    except FileNotFoundError:
        pass

    zip_path.unlink()
    backup_dir.rmdir()

    # прибирання
    test_file.unlink()
    test_dir.rmdir()

    print("All tests passed")
