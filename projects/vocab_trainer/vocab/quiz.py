import random
from datetime import date

from vocab.scheduler import get_due_words, update_entry
from vocab.text import is_correct, normalize


def pick_words(words: list[dict], today: date, limit: int) -> list[dict]:
    words_for_review = get_due_words(words, today)

    if not words_for_review or limit <= 0:
        return []

    amount = min(limit, len(words_for_review))
    picked_words = random.sample(words_for_review, amount)
    return picked_words


def run_quiz(words: list[dict], ask, show) -> dict[str, bool]:
    result = {}
    for entry in words:
        hint = f"{entry['word']} → "
        answer = ask(hint)

        if normalize(answer) == "q":
            break

        is_right = is_correct(answer, entry["translations"])
        result[entry["word"]] = is_right

        show(entry, is_right)
    return result


def apply_answers(
    words: list[dict], results: dict[str, bool], today: date
) -> list[dict]:
    return [
        update_entry(entry, results[entry["word"]], today)
        if entry["word"] in results
        else entry
        for entry in words
    ]


def summary(results: dict[str, bool]) -> tuple[int, int]:
    total = len(results)
    total_correct = sum(results.values())
    return (total_correct, total)


if __name__ == "__main__":
    silent = lambda entry, is_right: None
    today = date(2026, 12, 12)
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
    cat = {
        "word": "cat",
        "translations": {"кіт"},
        "level": 1,
        "next_review": date(2026, 12, 20),
    }
    words = [run, dog, cat]

    # pick_words
    picked = pick_words(words, today, 10)
    assert len(picked) == 2
    assert {w["word"] for w in picked} == {"run", "dog"}
    picked_one = pick_words(words, today, 1)
    assert len(picked_one) == 1
    assert picked_one[0]["word"] in {"run", "dog"}
    assert pick_words(words, today, 0) == []
    assert pick_words([], today, 5) == []
    assert [w["word"] for w in words] == ["run", "dog", "cat"]

    # run_quiz
    answers = iter(["  Бігти ", "кішка"])
    assert run_quiz([run, dog], lambda prompt: next(answers), silent) == {
        "run": True,
        "dog": False,
    }

    answers = iter(["q"])
    assert run_quiz([run, dog], lambda prompt: next(answers), silent) == {}

    answers = iter(["", "q"])
    assert run_quiz([run, dog], lambda prompt: next(answers), silent) == {"run": False}

    # apply_answers
    updated = apply_answers(words, {"run": True, "dog": False}, today)
    assert [w["word"] for w in updated] == ["run", "dog", "cat"]
    assert updated[0]["level"] == 4
    assert updated[0]["next_review"] == date(2026, 12, 19)
    assert updated[1]["level"] == 1
    assert updated[1]["next_review"] == date(2026, 12, 13)
    assert updated[2] == cat
    assert run["level"] == 3

    # summary
    assert summary({"run": True, "dog": False}) == (1, 2)
    assert summary({}) == (0, 0)

    print("All tests passed")
