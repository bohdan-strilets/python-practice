from datetime import date, timedelta

from vocab.config import INTERVALS, MAX_LEVEL, START_LEVEL


def next_level(level: int, correct: bool) -> int:
    if not correct:
        return START_LEVEL

    return min(level + 1, MAX_LEVEL)


def next_review_date(level: int, today: date) -> date:
    return today + timedelta(days=INTERVALS[level])


def update_entry(entry: dict, correct: bool, today: date) -> dict:
    updated_level = next_level(entry["level"], correct)
    updated_date = next_review_date(updated_level, today)
    return {**entry, "level": updated_level, "next_review": updated_date}


def is_due(entry: dict, today: date) -> bool:
    return entry["next_review"] <= today


def get_due_words(words: list[dict], today: date) -> list[dict]:
    return [word for word in words if is_due(word, today)]


if __name__ == "__main__":
    today = date(2026, 12, 12)

    # next_level
    assert next_level(1, True) == 2
    assert next_level(4, True) == 5
    assert next_level(5, True) == 5
    assert next_level(4, False) == 1
    assert next_level(1, False) == 1

    # next_review_date
    assert next_review_date(1, today) == date(2026, 12, 13)
    assert next_review_date(3, today) == date(2026, 12, 16)
    assert next_review_date(5, today) == date(2026, 12, 26)
    assert next_review_date(5, date(2026, 12, 25)) == date(2027, 1, 8)

    # update_entry
    entry = {
        "word": "run",
        "translations": {"бігти", "керувати"},
        "level": 3,
        "next_review": date(2026, 12, 12),
    }
    right = update_entry(entry, True, today)
    assert right["level"] == 4
    assert right["next_review"] == date(2026, 12, 19)
    assert right["word"] == "run"

    wrong = update_entry(entry, False, today)
    assert wrong["level"] == 1
    assert wrong["next_review"] == date(2026, 12, 13)

    assert entry["level"] == 3
    assert entry["next_review"] == date(2026, 12, 12)
    assert right is not entry

    # is_due
    assert is_due({**entry, "next_review": date(2026, 12, 11)}, today)
    assert is_due({**entry, "next_review": date(2026, 12, 12)}, today)
    assert not is_due({**entry, "next_review": date(2026, 12, 13)}, today)

    # get_due_words
    words = [
        {**entry, "word": "a", "next_review": date(2026, 12, 10)},
        {**entry, "word": "b", "next_review": date(2026, 12, 20)},
        {**entry, "word": "c", "next_review": date(2026, 12, 12)},
    ]
    assert [w["word"] for w in get_due_words(words, today)] == ["a", "c"]
    assert get_due_words([], today) == []

    print("All tests passed")
