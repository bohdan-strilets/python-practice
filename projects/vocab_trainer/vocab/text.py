import re


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def is_valid_word(word: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z](?:[A-Za-z '-]*[A-Za-z])?", word))


def parse_translations(raw: str) -> set[str]:
    parsed_words = set()
    for part in raw.split("/"):
        cleaned = normalize(part)
        if cleaned:
            parsed_words.add(cleaned)
    return parsed_words


def is_correct(answer: str, translations: set[str]) -> bool:
    return normalize(answer) in translations


if __name__ == "__main__":
    assert normalize("  Яблуко   Червоне ") == "яблуко червоне"
    assert normalize("APPLE") == "apple"
    assert normalize("   ") == ""

    assert is_valid_word("apple")
    assert is_valid_word("ice cream")
    assert is_valid_word("mother-in-law")
    assert is_valid_word("don't")
    assert is_valid_word("ice   cream")
    assert not is_valid_word("")
    assert not is_valid_word("-run")
    assert not is_valid_word("app1e")
    assert not is_valid_word("hello!")
    assert not is_valid_word("run;")
    assert not is_valid_word("hel!o")

    assert parse_translations("бігти/керувати") == {"бігти", "керувати"}
    assert parse_translations(" Бігти /  КЕРУВАТИ // ") == {"бігти", "керувати"}
    assert parse_translations("яблуко/Яблуко") == {"яблуко"}

    assert is_correct("  Бігти ", {"бігти", "керувати"})
    assert not is_correct("ходити", {"бігти", "керувати"})

    print("All tests passed")
