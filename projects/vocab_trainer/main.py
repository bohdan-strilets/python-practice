import sys
from datetime import date

from vocab import (
    BACKUP_DIR,
    DATA_FILE,
    DEFAULT_LIMIT,
    START_LEVEL,
    apply_answers,
    backup_words,
    colorize,
    count_by_level,
    count_due,
    format_stats,
    format_summary,
    format_table,
    format_translations,
    is_valid_word,
    load_words,
    normalize,
    parse_translations,
    pick_words,
    run_quiz,
    save_words,
    show_feedback,
    summary,
)

USAGE = """Використання:
  python main.py add <слово> <переклад[/переклад...]>
  python main.py quiz [кількість]
  python main.py list
  python main.py stats
  python main.py backup"""
EMPTY_DICTIONARY = (
    "Словник порожній. Додай слово: python main.py add <слово> <переклад>"
)


def error(message: str) -> int:
    print(colorize(message, "error"), file=sys.stderr)
    return 1


def warn_bad_lines(bad_lines: list[int]) -> None:
    if bad_lines:
        print(
            colorize(
                f"Пропущено битих рядків: {', '.join(str(number) for number in bad_lines)}",
                "warning",
            )
        )


def cmd_add(args: list[str]) -> int:
    if len(args) != 2:
        print(USAGE)
        return 1

    word, translations_row = args
    normalized_word = normalize(word)
    is_correct_word = is_valid_word(normalized_word)

    if not is_correct_word:
        return error(
            "Слово може містити лише латинські літери, пробіл, дефіс і апостроф"
        )
    if ";" in translations_row:
        return error("Переклад не може містити символ ;")

    parsed_translations = parse_translations(translations_row)
    if not parsed_translations:
        return error("Вкажи хоча б один переклад")

    words, _ = load_words(DATA_FILE)
    if any(entry["word"] == normalized_word for entry in words):
        return error(f"Слово {normalized_word} вже є у словнику")

    new_entry = {
        "word": normalized_word,
        "translations": parsed_translations,
        "level": START_LEVEL,
        "next_review": date.today(),
    }

    words.append(new_entry)
    save_words(DATA_FILE, words)
    print(
        colorize(
            f"Додано: {normalized_word} → {format_translations(new_entry)}", "success"
        )
    )
    return 0


def cmd_quiz(args: list[str]) -> int:
    if len(args) > 1:
        print(USAGE)
        return 1

    limit = DEFAULT_LIMIT
    if args:
        try:
            limit = int(args[0])
            if limit <= 0:
                raise ValueError
        except ValueError:
            return error("Кількість має бути додатним цілим числом")

    today = date.today()
    words, bad_lines = load_words(DATA_FILE)
    warn_bad_lines(bad_lines)
    picked_words = pick_words(words, today, limit)

    if not picked_words:
        print(format_summary(0, 0))
        return 0

    print(f"Слів на сьогодні: {len(picked_words)}. Введи переклад, q — вихід.")
    results = run_quiz(picked_words, input, show_feedback)

    if not results:
        print(colorize("Тест перервано", "warning"))
        return 0

    updated_words = apply_answers(words, results, today)
    save_words(DATA_FILE, updated_words)

    correct, total = summary(results)
    print(format_summary(correct, total))
    return 0


def cmd_list(args: list[str]) -> int:
    if args:
        print(USAGE)
        return 1

    words, bad_lines = load_words(DATA_FILE)

    warn_bad_lines(bad_lines)
    if not words:
        print(colorize(EMPTY_DICTIONARY, "warning"))
        return 0

    print(format_table(words))
    return 0


def cmd_stats(args: list[str]) -> int:
    if args:
        print(USAGE)
        return 1

    words, bad_lines = load_words(DATA_FILE)
    warn_bad_lines(bad_lines)
    if not words:
        print(colorize(EMPTY_DICTIONARY, "warning"))
        return 0

    total = len(words)
    due = count_due(words, date.today())
    by_level = count_by_level(words)
    print(format_stats(total, due, by_level))
    return 0


def cmd_backup(args: list[str]) -> int:
    if args:
        print(USAGE)
        return 1

    try:
        backup_path = backup_words(DATA_FILE, BACKUP_DIR, date.today())
    except FileNotFoundError:
        error("Словника ще немає, нічого зберігати")
        return 1

    print(colorize(f"Бекап збережено: {backup_path}", "success"))
    return 0


COMMANDS = {
    "add": cmd_add,
    "quiz": cmd_quiz,
    "list": cmd_list,
    "stats": cmd_stats,
    "backup": cmd_backup,
}


def main() -> int:
    if len(sys.argv) < 2:
        print(USAGE)
        return 1

    cmd_name = sys.argv[1]
    cmd_args = sys.argv[2:]
    command = COMMANDS.get(cmd_name)

    if command is None:
        print(f"Невідома команда: {cmd_name}")
        print(USAGE)
        return 1

    return command(cmd_args)


if __name__ == "__main__":
    code_exit = main()
    sys.exit(code_exit)
