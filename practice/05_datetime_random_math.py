"""
Python Core — Модулі datetime та time. Випадкові величини. Модуль math.
Практичні задачі на закріплення (6 задач)
"""

import math
import random
import secrets
import string
import time
from datetime import date, timedelta

# =============================================================================
# ЗАДАЧА 1. Передбач результат
# =============================================================================

# а) дати — високосні роки datetime враховує сам
d = date(2024, 2, 28)
print(d + timedelta(days=1))  # 2024-02-29
print(d + timedelta(days=2))  # 2024-03-01
print(date(2023, 2, 28) + timedelta(days=1))  # 2023-03-01

# б) різниця дат: дата - дата = timedelta; дата + timedelta = дата
delta = date(2025, 1, 1) - date(2024, 12, 25)
print(delta.days)  # 7 (ціле число; без .days виведе "7 days, 0:00:00")
print(type(delta))  # <class 'datetime.timedelta'>

# в) дати порівнюються як числа
print(date(2024, 5, 1) > date(2024, 4, 30))  # True

# г) math і округлення
print(math.floor(-2.5), math.ceil(-2.5))  # -3 -2 (floor — вниз, ceil — вгору)
print(round(2.5), round(3.5))  # 2 4 — банківське округлення (.5 -> до парного)
print(math.sqrt(16), type(math.sqrt(16)))  # 4.0 <class 'float'>
print(math.isclose(0.1 + 0.2, 0.3))  # True — закрито старий TODO

# Висновки:
# - round(0.5)=0, round(1.5)=2, round(2.5)=2, round(3.5)=4, round(4.5)=4
# - банківське округлення не завищує суму на великих обсягах даних
# - sqrt завжди повертає float


# =============================================================================
# ЗАДАЧА 2. Інформація про день народження
# -----------------------------------------------------------------------------
# Ввід ДД.ММ.РРРР -> повних років, день тижня, днів до наступного ДН.
# today передається параметром (так функції можна тестувати).
# =============================================================================

WEEKDAYS = (
    "Понеділок",
    "Вівторок",
    "Середа",
    "Четвер",
    "П’ятниця",
    "Субота",
    "Неділя",
)


def parse_date(text: str) -> date:
    day, month, year = text.split(".")
    return date(int(year), int(month), int(day))


def get_normalized_birth_day(birth_date: date) -> int:
    birth_day = birth_date.day
    birth_month = birth_date.month

    if birth_day == 29 and birth_month == 2:
        birth_day = 28

    return birth_day


def days_until_birth(birth_date: date, today: date) -> int:
    year = today.year
    birth_month = birth_date.month
    birth_day = get_normalized_birth_day(birth_date)

    next_birth = date(year, birth_month, birth_day)

    if next_birth < today:
        year += 1

    next_birth = date(year, birth_month, birth_day)
    return (next_birth - today).days


def age(birth_date: date, today: date) -> int:
    birth_year = birth_date.year
    current_year = today.year
    birth_day = get_normalized_birth_day(birth_date)

    output_age = current_year - birth_year
    next_birth = date(today.year, birth_date.month, birth_day)

    if next_birth <= today:
        return output_age
    else:
        return output_age - 1


# birth_input = input("Введіть дату народження (ДД.ММ.РРРР): ")
birth_input = "29.12.2000"


today = date.today()
birth_date = parse_date(birth_input)

weekday_index = date.weekday(birth_date)
weekday = WEEKDAYS[weekday_index]
user_age = age(birth_date, today)
to_next_birth_days = days_until_birth(birth_date, today)

print(f"Вам повних років: {user_age}")
print(f"Ви народились у: {weekday}")
print(f"До наступного дня народження: {to_next_birth_days} днів")

# Тести з фіксованою датою
TEST_TODAY = date(2026, 11, 26)

for text in [
    "15.03.1995",
    "26.11.2000",
    "27.11.2000",
    "01.01.2000",
    "29.05.1990",
    "29.02.2000",
]:
    test_birth = parse_date(text)
    print(
        text,
        age(test_birth, TEST_TODAY),
        days_until_birth(test_birth, TEST_TODAY),
        WEEKDAYS[test_birth.weekday()],
    )
# Очікую:
# 15.03.1995 31 109 Середа
# 26.11.2000 26 0 Неділя
# 27.11.2000 25 1 Понеділок
# 01.01.2000 26 36 Субота
# 29.05.1990 36 184 Вівторок
# 29.02.2000 26 94 Вівторок

# Нотатки ментора:
# - date, а не datetime: години не потрібні -> немає .date() скрізь
# - <= у віці: у день народження людині вже виповнилось нове число років
# - перевірка 29 лютого: І день, І місяць (інакше ламається 29 травня)
# - однакова логіка у двох функціях -> окрема функція
#   (баг виправили в одному місці і забули в іншому)
# - структура файлу: імпорти -> константи -> функції -> програма
# - date.weekday(birth_date) -> birth_date.weekday()
# ⭐ TODO: передавати рік у get_normalized_birth_day і переносити
#   29.02 лише в невисокосні роки (calendar.isleap)


# =============================================================================
# ЗАДАЧА 3. Тест на реакцію
# -----------------------------------------------------------------------------
# Випадкова пауза 2–5 с, потім СТАРТ!, вимір до Enter. 3 спроби,
# найкращий і середній результат. Фальстарт не зараховується.
# =============================================================================

ATTEMPTS_COUNT = 3
MIN_DELAY = 2
MAX_DELAY = 5
MIN_REACTION_MS = 100


def one_attempt(attempt_number: int, delay: float) -> int:
    print(f"Спроба {attempt_number}. Приготуйтесь...")
    time.sleep(delay)
    print("СТАРТ!")

    reaction_start = time.perf_counter()
    input()
    reaction_end = time.perf_counter()

    reaction_ms = (reaction_end - reaction_start) * 1000
    return round(reaction_ms)


def get_best_reaction(reactions: list[int]) -> int:
    return min(reactions)


def get_average_reaction(reactions: list[int]) -> int:
    return round(sum(reactions) / len(reactions))


def measure_reaction() -> None:
    reactions_ms: list[int] = []

    input("Натисніть Enter, щоб почати...")

    for attempt in range(ATTEMPTS_COUNT):
        random_delay = random.uniform(MIN_DELAY, MAX_DELAY)
        reaction = one_attempt(attempt + 1, random_delay)

        if reaction <= MIN_REACTION_MS:
            print("Фальстарт")
        else:
            print(f"Ваша реакція: {reaction} мс")
            reactions_ms.append(reaction)

    if reactions_ms:
        best_reaction = get_best_reaction(reactions_ms)
        print(f"Найкращий результат: {best_reaction} мс")

        average_reaction = get_average_reaction(reactions_ms)
        print(f"Середній результат: {average_reaction} мс")
    else:
        print("Жодна спроба не зарахована")


measure_reaction()

# Нотатки ментора:
# - "скільки тривало?" -> perf_counter(); "котра година?" -> time() / datetime
#   perf_counter не "стрибає" при зміні системного годинника
# - нова випадкова пауза в КОЖНІЙ спробі (всередині циклу); uniform — дробова
# - Enter до СТАРТ! потрапляє в буфер -> "реакція" ~0–1 мс -> фальстарт
# - не пускай погані дані в список — простіше, ніж фільтрувати потім
# - 0 замість "немає даних" — "фальшиве" значення, воно бреше


# =============================================================================
# ЗАДАЧА 4. Генератор паролів
# -----------------------------------------------------------------------------
# generate_password(length) -> пароль, що гарантовано проходить check_password
# =============================================================================

MIN_PASSWORD_LENGTH = 8
ALPHABET = string.ascii_letters + string.digits + string.punctuation


def check_password(password: str) -> list[str]:
    problems = []

    if len(password) < MIN_PASSWORD_LENGTH:
        problems.append(f"менше {MIN_PASSWORD_LENGTH} символів")
    if not any(char.isdigit() for char in password):
        problems.append("немає цифри")
    if not any(char.isupper() for char in password):
        problems.append("немає великої літери")
    if not any(char.islower() for char in password):
        problems.append("немає малої літери")
    if not any(not char.isalnum() for char in password):
        problems.append("немає спецсимволу")

    return problems


def generate_password(length: int) -> str:
    password = ""

    if length < MIN_PASSWORD_LENGTH:
        return password

    while True:
        password = "".join(secrets.choice(ALPHABET) for _ in range(length))
        if not check_password(password):
            break

    return password


def test_generate_password(number: int) -> None:
    for _ in range(number):
        random_length = random.randint(MIN_PASSWORD_LENGTH, 64)
        password = generate_password(random_length)

        if check_password(password) or len(password) != random_length:
            print(f"Помилка, проблемний пароль: {password}")
            return

    print(f"Перевірено {number} паролів: усі надійні ✅")


test_generate_password(10_000)

# Нотатки ментора:
# - "генеруй, поки не пройде перевірку" — простий і надійний підхід
#   альтернатива: по символу з кожної категорії + решта + перемішати
# - random — псевдовипадковий (передбачуваний через seed);
#   secrets — випадковість від ОС, для паролів і токенів
# - _ — змінна-заглушка, коли значення не потрібне
# - тест має перевіряти ВСЕ, що обіцяє функція (і надійність, і довжину)
#   і вміти впасти; перевіряй тест, навмисно ламаючи код
# - 10_000 — підкреслення розділяє розряди для читабельності
# TODO: у повідомленні про помилку показувати причину
#       (просили N, отримали M / список проблем)


# =============================================================================
# ЗАДАЧА 5. Вгадай число
# -----------------------------------------------------------------------------
# Випадкове число 1–100; підказки "Більше!" / "Менше!";
# некоректний ввід не рахується; кількість спроб залежить від діапазону.
# =============================================================================

MIN_NUMBER = 1
MAX_NUMBER = 100
NUMBER_ATTEMPTS = 1
MAX_ATTEMPTS = math.ceil(math.log2(MAX_NUMBER))


def normalize_user_input() -> int:
    while True:
        user_input = input(f"Спроба {NUMBER_ATTEMPTS}: ")

        if not user_input.isdigit():
            print(f"Потрібно ввести число від {MIN_NUMBER} до {MAX_NUMBER}")
        else:
            user_number = int(user_input)
            return user_number


def finished_message() -> None:
    if MAX_ATTEMPTS == 0:
        print(f"Спроби закінчились. Я загадав {random_number}.")


random_number = random.randint(MIN_NUMBER, MAX_NUMBER)
print(f"Я загадав число від {MIN_NUMBER} до {MAX_NUMBER}. У вас {MAX_ATTEMPTS} спроб.")


while MAX_ATTEMPTS:
    user_number = normalize_user_input()

    if user_number > random_number:
        NUMBER_ATTEMPTS += 1
        MAX_ATTEMPTS -= 1
        print("Менше!")
    elif user_number < random_number:
        NUMBER_ATTEMPTS += 1
        MAX_ATTEMPTS -= 1
        print("Більше!")
    elif user_number == random_number:
        print(f"Вгадали за {NUMBER_ATTEMPTS} спроб! 🎉")
        break

finished_message()

# Нотатки ментора:
# - log2: скільки разів можна ділити діапазон навпіл;
#   ceil — бо спроб має вистачити ГАРАНТОВАНО (2^6 = 64 < 100 <= 128 = 2^7)
# - ВЕЛИКІ літери = обіцянка "не змінюється"; NUMBER_ATTEMPTS і MAX_ATTEMPTS
#   змінюються — це не константи
# - два лічильники для одного й того самого -> достатньо одного
# - число поза діапазоном (0, 500) зараз приймається і рахується як спроба
# - функції "підглядають" за глобальними змінними -> передавати параметрами
# - "працює" != "добре написано": проблеми видно, коли код треба ЗМІНИТИ
#   (зіграти ще раз, змінити правила, знайти баг)
#
# Еталонний розв'язок для порівняння:
#
# MIN_NUMBER = 1
# MAX_NUMBER = 100
# NUMBERS_COUNT = MAX_NUMBER - MIN_NUMBER + 1
# MAX_ATTEMPTS = math.ceil(math.log2(NUMBERS_COUNT + 1))
#
#
# def get_guess(attempt: int) -> int:
#     while True:
#         user_input = input(f"Спроба {attempt}: ").strip()
#         if user_input.isdigit():
#             guess = int(user_input)
#             if MIN_NUMBER <= guess <= MAX_NUMBER:
#                 return guess
#         print(f"Введіть ціле число від {MIN_NUMBER} до {MAX_NUMBER}")
#
#
# def play() -> None:
#     secret = random.randint(MIN_NUMBER, MAX_NUMBER)
#     print(f"Я загадав число від {MIN_NUMBER} до {MAX_NUMBER}. У вас {MAX_ATTEMPTS} спроб.")
#
#     for attempt in range(1, MAX_ATTEMPTS + 1):
#         guess = get_guess(attempt)
#
#         if guess == secret:
#             print(f"Вгадали за {attempt} спроб! 🎉")
#             return
#         if guess < secret:
#             print("Більше!")
#         else:
#             print("Менше!")
#
#     print(f"Спроби закінчились. Я загадав {secret}.")
#
#
# play()


# =============================================================================
# ЗАДАЧА 6. Обчислення π методом Монте-Карло ⭐⭐
# -----------------------------------------------------------------------------
# Квадрат 1×1, чверть кола радіусом 1. Частка точок всередині ≈ π / 4.
# π ≈ 4 × (точок всередині) / (всього точок)
# Точка всередині, якщо x² + y² <= 1 (теорема Піфагора).
# =============================================================================

POINTS_COUNT = (1_000, 100_000, 1_000_000, 5_000_000, 10_000_000)


def generate_point() -> tuple[float, float]:
    x = random.random()
    y = random.random()

    return (x, y)


def estimate_pi(points: int) -> float:
    inside_points = 0

    for _ in range(points):
        x, y = generate_point()

        if x**2 + y**2 <= 1:
            inside_points += 1

    return 4 * inside_points / points


def print_results_table() -> None:
    for points in POINTS_COUNT:
        start = time.perf_counter()
        approximation = estimate_pi(points)
        end = time.perf_counter()
        duration = end - start
        relative_error = abs((approximation - math.pi) / math.pi * 100)
        print(
            f"Точок: {points:<15} π ≈ {approximation:<15.5f} похибка: {relative_error:.2f}% час: {duration:.5f}c"
        )


print_results_table()

# Результат одного запуску:
# Точок: 1000      π ≈ 3.18800  похибка: 1.4772%  час: 0.00026c
# Точок: 100000    π ≈ 3.14640  похибка: 0.1530%  час: 0.02652c
# Точок: 1000000   π ≈ 3.14235  похибка: 0.0242%  час: 0.26855c
# Точок: 5000000   π ≈ 3.14106  похибка: 0.0168%  час: 1.35848c
# Точок: 10000000  π ≈ 3.14173  похибка: 0.0044%  час: 2.60043c

# Нотатки ментора:
# - точок у 100 разів більше -> час у ~100 разів більше,
#   а похибка лише у ~10 разів менша (похибка ~ 1/√N) — спадна віддача
# - random.seed(42) -> однакова "випадкова" послідовність при кожному запуску
#   -> відтворюваність експериментів у Data Science
# - Монте-Карло: відповідь через багато випадкових експериментів
#   (фінанси, логістика, DS, Monte Carlo Tree Search)
# - формат % у f-рядку сам множить на 100 — не множити двічі
# - .2 без f — 2 ЗНАЧУЩІ цифри (може бути наукова нотація); .2f — 2 знаки після коми
# - на 5–10 млн точок похибку краще виводити з .4f
# - NumPy зробить той самий розрахунок у 10–20 разів швидше, без циклу
