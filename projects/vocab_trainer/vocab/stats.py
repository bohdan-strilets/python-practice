from datetime import date

from vocab.config import MAX_LEVEL, START_LEVEL
from vocab.scheduler import get_due_words


def count_by_level(words: list[dict]) -> dict[int, int]:
    level_count = {level: 0 for level in range(START_LEVEL, MAX_LEVEL + 1)}
    for entry in words:
        level_count[entry["level"]] += 1
    return level_count


def count_due(words: list[dict], today: date) -> int:
    return len(get_due_words(words, today))


if __name__ == "__main__":
    today = date(2026, 12, 14)

    def make(level: int, day: int) -> dict:
        return {
            "word": "w",
            "translations": {"т"},
            "level": level,
            "next_review": date(2026, 12, day),
        }

    words = [make(1, 13), make(1, 14), make(3, 20), make(4, 14), make(4, 30)]

    assert count_by_level(words) == {1: 2, 2: 0, 3: 1, 4: 2, 5: 0}
    assert count_by_level([]) == {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    assert count_due(words, today) == 3
    assert count_due([], today) == 0

    print("All tests passed")
