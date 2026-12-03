"""
Python Core — Функції, область видимості змінних (LEGB)
Практичні задачі на закріплення (6 задач)
"""

# =============================================================================
# ЗАДАЧА 1. Передбач результат (LEGB)
# -----------------------------------------------------------------------------
# Порядок пошуку імен: L -> E -> G -> B
#   Local -> Enclosing -> Global -> Built-in (останній!)
# Python зупиняється на ПЕРШОМУ знайденому імені.
# =============================================================================

# а) 20, потім 10 — x у функції локальна і глобальну не чіпає
x = 10


def show():
    x = 20
    print(x)


show()
print(x)


# б) UnboundLocalError
# Присвоєння (а += — це присвоєння) робить count ЛОКАЛЬНОЮ для всієї функції.
# += спершу читає локальну count, а її ще не створено.
# Якби у функції був лише print(count) — знайшлася б глобальна.
#
# count = 0
#
# def increment():
#     count += 1
#
# increment()
# print(count)


# в) 8 — global дозволяє змінювати глобальну змінну
total = 0


def add_to_total(n):
    global total
    total += n


add_to_total(5)
add_to_total(3)
print(total)


# г) changed — inner бере значення message у момент ВИКЛИКУ, а не створення
def outer_msg():
    message = "outer"

    def inner():
        print(message)

    message = "changed"
    inner()


outer_msg()


# ґ) 3 — nonlocal дозволяє змінювати змінну охоплюючої функції (E)
def outer():
    counter = 0

    def inner():
        nonlocal counter
        counter += 1
        return counter

    inner()
    inner()
    return inner()


print(outer())


# д) Hello, Bohdan / None — функція без return повертає None
def greet(name):
    print(f"Hello, {name}")


result = greet("Bohdan")
print(result)


# е) TypeError: 'int' object is not callable
# len = 5 — це Global (G), а вбудована len — Built-in (B).
# G знаходиться раніше, тож глобальна змінна ЗАТІНЯЄ вбудовану функцію,
# і len([1, 2, 3]) — це спроба викликати число 5.
# Як "полагодити" в REPL / Jupyter: del len
#
# len = 5
# print(len([1, 2, 3]))

# Висновки:
# - не називай змінні як вбудовані функції: list, str, dict, len, sum, max, input, type
# - print показує значення; return віддає його тому, хто викликав


# =============================================================================
# ЗАДАЧА 2. Знайди помилку
# =============================================================================


# а) Хочу отримати суму і вивести її подвоєною
def get_sum(a, b):
    return a + b


total = get_sum(3, 4)
print(total * 2)
# Було print замість return: функція повертала None
# -> TypeError: не можна помножити None на число (а перед цим виводилось 7)


# б) Функція має повернути "парне" або "непарне"
def parity(n):
    if n % 2 == 0:
        return "парне"
    return "непарне"


print(parity(7))
# Було print("непарне") замість return — виводилось "непарне", потім None


# в) ⭐ Кожен виклик має повертати новий список з одним елементом
def add_item(item, items=None):
    if items == None:
        items = []
    items.append(item)
    return items


print(add_item("a", []))
print(add_item("b", []))
print(add_item("c", []))

# Було items=[] -> ['a'], ['a', 'b'], ['a', 'b', 'c']
# Чому: значення за замовчуванням обчислюється ОДИН раз — коли Python
#       виконує рядок def. Усі виклики без items отримують ТОЙ САМИЙ список.
# - рядок def (з дефолтами) виконується один раз
# - тіло функції виконується при КОЖНОМУ виклику
# - з immutable-дефолтами (0, "", None) такої проблеми немає
# TODO:
# - прибрати [] з викликів — інакше перевірка на None ніколи не спрацьовує
# - == None -> is None (None існує в єдиному екземплярі)


# =============================================================================
# ЗАДАЧА 3. Прості числа
# -----------------------------------------------------------------------------
# is_prime(n) -> bool
# primes_up_to(limit) -> список простих від 2 до limit включно
# =============================================================================


def is_prime(n: int) -> bool:
    if n < 2:
        return False

    for number in range(2, n - 1):
        if n % number == 0:
            return False

    return True


def primes_up_to(limit: int) -> list[int]:
    prime_numbers = []

    for number in range(2, limit + 1):
        if is_prime(number):
            prime_numbers.append(number)

    return prime_numbers


print(primes_up_to(50))
# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]

# Нотатки ментора:
# - алгоритм = визначення: ділимо на всі числа між 1 і n;
#   хоча б одна нульова остача -> не просте
# - return False — щойно знайдено дільник; return True — ПІСЛЯ циклу
# - range(2, n - 1) працює, бо n - 1 ніколи не ділить n (при n > 2),
#   але свідома межа — range(2, n)
# ⭐ TODO: перевіряти дільники лише до квадратного кореня з n


# =============================================================================
# ЗАДАЧА 4. Перевірка пароля
# -----------------------------------------------------------------------------
# check_password(password) -> список проблем (порожній, якщо пароль надійний)
# Правила: >= 8 символів, цифра, велика, мала, спецсимвол.
# =============================================================================

MIN_PASSWORD_LENGTH = 8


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


while True:
    input_password = input("Введіть пароль: ")
    validation_messages = check_password(input_password)

    if validation_messages:
        print("Пароль ненадійний:")
        for message in validation_messages:
            print(f"- {message}")
        continue
    break

print("Пароль надійний ✅")

# Нотатки ментора:
# - функція ПОВЕРТАЄ результат, друкує той, хто викликав
# - any() — хоча б один True; all() — всі True; обидва зупиняються,
#   щойно відповідь відома (short-circuit)
# - вираз всередині any(...) — генераторний вираз ("цикл в один рядок")
# - not any(X) == all(not X);  not any(not X) == all(X)
# - з запереченнями не вгадуй: переклади умову реченням
#   і перевір на двох прикладах
# - list, а не set: порядок повідомлень має бути передбачуваним
# - all([]) == True, any([]) == False


# =============================================================================
# ЗАДАЧА 5. Частота слів
# -----------------------------------------------------------------------------
# clean_word(word)       -> слово в нижньому регістрі без розділових знаків
# count_words(text)      -> словник {слово: кількість}
# top_words(counts, n)   -> список n найчастіших слів
# =============================================================================


def clean_word(word: str) -> str:
    cleaned_string = ""

    for char in word:
        if char.isalnum():
            cleaned_string += char.lower()

    return cleaned_string


def count_words(text: str) -> dict[str, int]:
    counter_words = {}

    for word in text.split():
        cleaned_word = clean_word(word)
        if not cleaned_word:
            continue

        if counter_words.get(cleaned_word):
            counter_words[cleaned_word] += 1
        else:
            counter_words[cleaned_word] = 1

    return counter_words


def top_words(counts: dict[str, int], n: int) -> list[str]:
    sortted_counts = sorted(counts, key=counts.get, reverse=True)  # type: ignore
    return sortted_counts[:n]


text = "hello - World sd sd sd sadiwejd world"
counts = count_words(text)
print(counts)
print(top_words(counts, 2))

# Нотатки ментора:
# - велика задача -> маленькі функції, кожна робить одну річ
# - get() лише ЧИТАЄ; щоб змінити словник, потрібне присвоєння
# - коротка форма лічильника: dict[key] = dict.get(key, 0) + 1
# - зріз [:n] не падає, навіть якщо n більший за довжину
# - Pylance "No overloads for sorted": counts.get може повернути None;
#   # type: ignore заклеює попередження на ВСЬОМУ рядку
# - sortted_counts -> words_by_frequency (опечатка + краща назва)


# =============================================================================
# ЗАДАЧА 6. Рекурсія ⭐
# -----------------------------------------------------------------------------
# Рекурсія = базовий випадок + крок, що наближає до нього.
# Значення базового випадку має бути НЕЙТРАЛЬНИМ:
#   1 для множення, 0 для додавання.
# =============================================================================


# Базовий випадок: одноцифрове число — саме собі сума цифр
# Крок: остання цифра (n % 10) + сума цифр решти (n // 10)
def sum_digits(n: int) -> int:
    if n <= 9:
        return n
    else:
        return n % 10 + sum_digits(n // 10)


print(sum_digits(1234))  # 10
print(sum_digits(7))  # 7
print(sum_digits(0))  # 0
print(sum_digits(9999))  # 36
print(sum_digits(-1234))  # -1234 — від'ємні числа за межами умови


# Базовий випадок: exp == 0 -> 1 (з return 0 усе множиться на 0)
# Крок: base * power(base, exp - 1)
def power(base: int, exp: int) -> int:
    if exp == 0:
        return 1
    else:
        return base * power(base, exp - 1)


print(power(2, 10))  # 1024
print(power(5, 3))  # 125
print(power(7, 0))  # 1
print(power(0, 5))  # 0


# Базовий випадок: порожній список -> []
# Крок: "перший елемент + решта"; якщо перший — список, розгортаємо і його
#       (два рекурсивні виклики = розгалуження)
def flatten(nested) -> list:
    if not nested:
        return []

    first_item = nested[0]
    rest_items = nested[1:]

    if isinstance(first_item, list):
        return flatten(first_item) + flatten(rest_items)
    else:
        return [first_item] + flatten(rest_items)


print(flatten([1, 2, 3]))  # [1, 2, 3]
print(flatten([1, [2, 3]]))  # [1, 2, 3]
print(flatten([1, [2, 3], [4, [5, [6]]]]))  # [1, 2, 3, 4, 5, 6]
print(flatten([]))  # []
print(flatten([[[]]]))  # []

# Нотатки ментора:
# - ліміт глибини рекурсії ~1000 -> RecursionError
# - у цій версії flatten кожен елемент — окремий рівень рекурсії;
#   версія з циклом for використовує рекурсію лише для вкладеності
# - isinstance() краще за type() == ..., бо враховує наслідування
# - else після return можна прибрати (early exit)
# - TODO: анотація типу для параметра nested
