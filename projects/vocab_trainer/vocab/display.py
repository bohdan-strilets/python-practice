from colorama import Fore, Style, just_fix_windows_console

just_fix_windows_console()

COLORS = {"success": Fore.GREEN, "warning": Fore.YELLOW, "error": Fore.RED}
TRANSLATION_SEPARATOR = ", "
BAR_SYMBOL = "█"


def colorize(text: str, color: str) -> str:
    return COLORS[color] + text + Style.RESET_ALL


def format_translations(entry: dict) -> str:
    return TRANSLATION_SEPARATOR.join(sorted(entry["translations"]))


def format_feedback(entry: dict, is_right: bool) -> str:
    if is_right:
        return colorize("✓", "success")

    translations = format_translations(entry)
    return colorize(f"✗ правильно: {translations}", "error")


def show_feedback(entry: dict, is_right: bool) -> None:
    print(format_feedback(entry, is_right))


def format_summary(correct: int, total: int) -> str:
    if total == 0:
        return colorize("Немає слів для повторення", "warning")

    percent = (correct / total) * 100

    if percent >= 80:
        color = "success"
    elif percent >= 50:
        color = "warning"
    else:
        color = "error"

    return colorize(f"Результат: {correct}/{total} ({percent:.0f}%)", color)


def create_table_line(
    word: str, translations: str, level: str, next_review: str
) -> str:
    return f"{word:<15} {translations:<20} {level:<15} {next_review:<15}"


def format_table(words: list[dict]) -> str:
    header = create_table_line("word", "translations", "level", "next review")
    lines = [header]

    for entry in words:
        translations = format_translations(entry)
        line = create_table_line(
            entry["word"],
            translations,
            str(entry["level"]),
            entry["next_review"].isoformat(),
        )
        lines.append(line)

    return "\n".join(lines)


def format_stats(total: int, due: int, by_level: dict[int, int]) -> str:
    stats = [f"Всього слів: {total}", f"На сьогодні: {due}"]
    for level, amount in by_level.items():
        stats.append(f"Рівень {level}: {BAR_SYMBOL * amount} {amount}")
    return "\n".join(stats)


if __name__ == "__main__":
    from datetime import date

    run = {
        "word": "run",
        "translations": {"бігти", "керувати"},
        "level": 3,
        "next_review": date(2026, 12, 10),
    }
    dog = {
        "word": "dog",
        "translations": {"пес"},
        "level": 2,
        "next_review": date(2026, 12, 12),
    }

    # format_feedback
    ok = format_feedback(run, True)
    assert "✓" in ok and Fore.GREEN in ok and ok.endswith(Style.RESET_ALL)
    bad = format_feedback(run, False)
    assert "✗" in bad and Fore.RED in bad
    assert "бігти, керувати" in bad

    # format_summary
    assert "Немає слів" in format_summary(0, 0)
    s = format_summary(7, 10)
    assert "7/10" in s and "70%" in s and Fore.YELLOW in s
    assert Fore.GREEN in format_summary(8, 10)
    assert Fore.RED in format_summary(4, 10)

    # format_table
    table = format_table([run, dog])
    lines = table.split("\n")
    assert len(lines) == 3
    assert lines[1].startswith("run")
    assert "бігти, керувати" in lines[1]
    assert "2026-12-12" in lines[2]
    assert len(format_table([]).split("\n")) == 1

    # візуальна перевірка
    show_feedback(run, True)
    show_feedback(run, False)
    print(format_summary(7, 10))
    print(table)

    # format_stats
    stats = format_stats(5, 3, {1: 2, 2: 0, 3: 1, 4: 2, 5: 0})
    stats_lines = stats.split("\n")
    assert len(stats_lines) == 7
    assert "5" in stats_lines[0]
    assert "3" in stats_lines[1]
    assert "██" in stats_lines[2] and "2" in stats_lines[2]
    assert "█" not in stats_lines[3]
    print(stats)

    print("All tests passed")
