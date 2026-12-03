"""
Python Core — Робота з рядками та колекції
Практичні задачі на закріплення (9 задач)
"""

import copy

# =============================================================================
# ЗАДАЧА 1. Передбач результат
# -----------------------------------------------------------------------------
# Без запуску передбачити, що виведе кожен рядок.
# Теми: індекси, зрізи, методи рядків, оператор in,
#       посилання на об'єкти, copy(), is vs ==
# =============================================================================

s = "Python Core"
print(s[0], s[-1])  # P e
print(s[::-1])  # eroC nohtyP — копія рядка у зворотному порядку
print(s[7:])  # Core — якщо кінець зрізу не вказано, береться до кінця рядка
print(s.lower().count("o"))  # 2
print("core" in s)  # False — пошук чутливий до регістру

a = [1, 2, 3]  # створює список з числами
b = a  # b — посилання на той самий об'єкт, що й a
c = a.copy()  # c — окремий новий список (копія a)
b.append(4)  # змінює спільний об'єкт, тож зміниться і a
print(a)  # [1, 2, 3, 4]
print(c)  # [1, 2, 3]
print(a is b, a is c, a == c)  # True False False

# Висновки:
# - s[7:] і s[7:-1] — різні речі: -1 як кінець не включається
# - is  — чи це ТОЙ САМИЙ об'єкт
# - ==  — чи однаковий ВМІСТ
# - кома всередині print() розділяє окремі аргументи (не як comma operator у JS)


# =============================================================================
# ЗАДАЧА 2. Нормалізатор імені
# -----------------------------------------------------------------------------
# Користувач вводить ім'я та прізвище абияк. Вивести:
#
#   Введіть ім'я та прізвище:    bOHDAN    sTRILETS
#   Повне ім'я: Bohdan Strilets
#   Ініціали: B.S.
#   Довжина імені без пробілів: 14
# =============================================================================

user_input = input("Введіть ім'я та прізвище: ").title()
list_name = user_input.split()

full_name = " ".join(list_name)
initials = f"{list_name[0][0]}.{list_name[1][0]}."
name_length = len("".join(list_name))

print(f"Повне ім'я: {full_name}")
print(f"Ініціали: {initials}")
print(f"Довжина імені без пробілів: {name_length}")

# Нотатки ментора:
# - split() без аргументів сам прибирає зайві пробіли — strip() не потрібен
# - назва list_name описує тип, а не зміст; краще name_parts
# ✅ TODO закрито (03_conditions_and_loops.py, задача 5 — Нормалізатор імені 2.0):
# - одне слово  -> IndexError на list_name[1]
# - три слова   -> ініціали беруться з імені та по батькові, прізвище губиться


# =============================================================================
# ЗАДАЧА 3. Паліндром
# -----------------------------------------------------------------------------
# Перевірити, чи фраза є паліндромом. Регістр і пробіли не враховуються.
# Без if. Вивід: "Паліндром: True" / "Паліндром: False"
#
# Тести:
#   "А роза упала на лапу Азора" -> True
#   "Козак з казок"              -> True
#   "Python"                     -> False
#   "abba"                       -> True
#   "a"                          -> True
#   "Я несу гусеня!"             -> False (через "!")
# =============================================================================

# user_input = input("Введіть фразу: ")
# user_input = "А роза упала на лапу Азора"
user_input = "Я несу гусеня!"

formatted_words = user_input.strip().lower().split()
formatted_str = "".join(formatted_words)
reverse_str = formatted_str[::-1]

last_symbol = formatted_str[-1]
is_letter = last_symbol.isalnum()
str_without_symbols = reverse_str[1::]

is_palindrom = formatted_str == reverse_str

print(f"Паліндром: {is_palindrom}")
print(is_letter)
print(str_without_symbols)

# Нотатки ментора:
# - strip() зайвий — split() вже прибирає пробіли по краях
# - правильно: palindrome (з "e" в кінці)
# - is_letter / str_without_symbols — експеримент, у логіці не використовуються
# ✅ TODO закрито (03_conditions_and_loops.py, задача 6 — Паліндром 2.0):
#   прибрати розділові знаки через isalnum()


# =============================================================================
# ЗАДАЧА 4. Навички команди (множини)
# -----------------------------------------------------------------------------
# Вивести:
#   1. навички, які є в обох
#   2. навички, які є тільки в Анни
#   3. усі унікальні навички, відсортовані за алфавітом (список)
#   4. кількість унікальних навичок Анни
#   ⭐ навички, які є тільки в одного з двох
# =============================================================================

anna_skills = ["python", "sql", "pandas", "git", "python", "docker"]
oleh_skills = ["javascript", "git", "sql", "react", "git"]

anna_skills_set = set(anna_skills)
oleh_skills_set = set(oleh_skills)

common_skills = anna_skills_set & oleh_skills_set
only_anna_skills = anna_skills_set - oleh_skills_set
skills_least_one_person_has = anna_skills_set ^ oleh_skills_set
all_unique_skills = sorted(anna_skills_set | oleh_skills_set)
count_anna_unique_skills = len(anna_skills_set)

print(f"Спільні: {common_skills}")
print(f"Тільки в Анни: {only_anna_skills}")
print(f"Усі навички: {all_unique_skills}")
print(f"Тільки в одного: {skills_least_one_person_has}")
print(f"Унікальних навичок Анни: {count_anna_unique_skills}")

# Нотатки ментора:
# - &  перетин | -  різниця | |  об'єднання | ^  симетрична різниця
# - операції над множинами вже повертають set — обгортати в set() не треба
# - sorted() з множини повертає list
# - skills_least_one_person_has читається як "хоча б в одного" (це |),
#   а ^ — це "рівно в одного"; краще exclusive_skills


# =============================================================================
# ЗАДАЧА 5. Кошик покупок (словники)
# -----------------------------------------------------------------------------
#   1. Додати "cheese" з ціною 18.9
#   2. Змінити ціну "milk" на 4.2
#   3. Видалити "bread", отримавши його ціну
#   4. Отримати ціну "banana" без падіння (0, якщо немає)
#   5. Загальна вартість з точністю до 2 знаків
#   ⭐ 6. Назва найдорожчого товару
# =============================================================================

prices = {"apple": 4.5, "bread": 6.0, "milk": 3.8}
print(f"Крок 0: {prices}")
prices.update({"cheese": 18.9})
print(f"Крок 1: {prices}")
prices["milk"] = 4.2
print(f"Крок 2: {prices}")
bread_price = prices.pop("bread")
print(f"Ціна хліба: {bread_price}")
print(f"Крок 3: {prices}")
banana_price = prices.get("banana", 0)
print(f"Ціна банана: {banana_price}")
print(f"Крок 4: {prices}")
print(f"Загальна сума: {sum(prices.values()):.2f}")
print(f"Найдорожчий товар: {max(prices, key=prices.get)}")  # type: ignore

# Нотатки ментора:
# - додавання і зміна ключа мають однаковий синтаксис: prices["key"] = value
#   update() зручний для кількох ключів одразу
# - pop() видаляє і повертає значення; del — тільки видаляє
# - get(key, default) не падає; prices["banana"] -> KeyError
# - max(prices) перебирає КЛЮЧІ і порівнює рядки посимвольно (не за довжиною)
# - key= — функція, яку max() застосовує до кожного елемента;
#   порівнюються результати, а повертається сам елемент
# - prices.get без дужок — передаємо функцію як об'єкт (як callback у JS)


# =============================================================================
# ЗАДАЧА 6. Мутація списку
# -----------------------------------------------------------------------------
# Маєш my_list = [2024, 3.12]. Не створюючи нових списків, тільки мутуючи
# цей, отримай [2024, 'Python', 3.12, 'Core', 'AI'] — трьома різними методами.
# Потім видали 3.12 так, щоб отримати його у змінну; виведи змінну і список.
# =============================================================================

my_list = [2024, 3.12]
my_list.insert(1, "Python")
my_list.extend(["Core"])
my_list.append("AI")

index = my_list.index(3.12)
number = my_list.pop(index)

print(f"number: {number}")
print(f"my_list: {my_list}")

# Нотатки ментора:
# - insert / extend / append — мутують список і повертають None
# - pop(index) видаляє І повертає елемент; remove(value) — тільки видаляє


# =============================================================================
# ЗАДАЧА 7. Статистика тексту
# -----------------------------------------------------------------------------
#   Введіть речення: Python is great and Python is fun
#   Слів усього: 7
#   Унікальних слів: 5
#   Унікальні слова за алфавітом: ['and', 'fun', 'great', 'is', 'python']
#   Перше слово: Python
#   Останнє слово: fun
#   Найдовше слово: Python
#   Символів без пробілів: 27
# =============================================================================

user_input = input("Введіть речення: ")

words = user_input.split()
unique_lower_words = set(user_input.lower().split())

total_words = len(words)
total_unique_words = len(unique_lower_words)

first_word = words[0]
last_word = words[-1]

sorted_unique_words = sorted(unique_lower_words)
max_length_word = max(words, key=len)
total_chars_without_spaces = len("".join(words))

print(f"Слів усього: {total_words}")
print(f"Унікальних слів: {total_unique_words}")
print(f"Унікальні слова за алфавітом: {sorted_unique_words}")
print(f"Перше слово: {first_word}")
print(f"Останнє слово: {last_word}")
print(f"Найдовше слово: {max_length_word}")
print(f"Символів без пробілів: {total_chars_without_spaces}")

# Нотатки ментора:
# - set() прибирає дублікати; sorted() з множини повертає list
# - max(words, key=len) — той самий прийом з key=, що й у задачі 5
# TODO: розділові знаки ("fun!" і "fun" — зараз різні слова)
#       підказка: clean_word() з 04_functions_scope.py, задача 5
# TODO: порожній ввід -> IndexError на words[0]


# =============================================================================
# ЗАДАЧА 8. Класний журнал (словник зі списками)
# -----------------------------------------------------------------------------
# По кроках, з виводом після кожного:
#   1. Додай Олегу оцінку 11 — мутуй наявний список, не перезаписуй
#   2. Додай учня "Ira" з оцінками [12, 12]
#   3. Середній бал Анни з точністю до 2 знаків
#   4. Кількість учнів і відсортований список імен
#   ⭐ 5. journal_copy = journal.copy(), додай Анні оцінку 1 у копії.
#        Виведи оригінал. Що сталося, чому і як цього уникнути?
# =============================================================================

journal = {
    "Anna": [10, 12, 11],
    "Oleh": [8, 9],
}

oleh_grades = journal["Oleh"]
oleh_grades.append(11)
print(f"Олег: {oleh_grades}")

journal["Ira"] = [12, 12]
print(f"Журнал: {journal}")

anna_grades = journal["Anna"]
average_anna_grades = sum(anna_grades) / len(anna_grades)
print(f"Анна: {anna_grades}")
print(f"Середній бал Анни: {average_anna_grades:.2f}")

total_students = len(journal)
sorted_student_names = sorted(journal)
print(f"Кількість учнів: {total_students}")
print(f"Відсортований список учнів: {sorted_student_names}")

journal_copy = journal.copy()
anna_copy = journal_copy["Anna"]
anna_copy.append(1)
print(f"Журнал оригінал (поверхневе копіювання): {journal}")

journal_copy = copy.deepcopy(journal)
anna_copy = journal_copy["Anna"]
anna_copy.append(1)
print(f"Журнал оригінал: {journal}")
print(f"Журнал копія (глибоке копіювання): {journal_copy}")

# Нотатки ментора:
# - copy() — поверхнева копія: новий словник, але списки всередині ТІ САМІ
#   -> оцінка 1 потрапляє і в оригінал
# - deepcopy() копіює й вкладені об'єкти
# - УВАГА: після кроку ⭐ в оригіналі Анни вже є оцінка 1 (з поверхневої копії),
#   тому "чистий" оригінал виводиться лише до цього кроку


# =============================================================================
# ЗАДАЧА 9. Решта в касі
# -----------------------------------------------------------------------------
# Сума покупки і сума від покупця -> скільки купюр кожного номіналу
# (100, 50, 20, 10, 5, 2, 1) видати рештою. Без циклів.
# =============================================================================

purchase_amount = int(input("Сума покупки (грн): "))
paid_amount = int(input("Покупець дав (грн): "))

change_for_buyer = paid_amount - purchase_amount
remainder = change_for_buyer

count_100 = remainder // 100
remainder = remainder % 100

count_50 = remainder // 50
remainder = remainder % 50

count_20 = remainder // 20
remainder = remainder % 20

count_10 = remainder // 10
remainder = remainder % 10

count_5 = remainder // 5
remainder = remainder % 5

count_2 = remainder // 2
remainder = remainder % 2

count_1 = remainder

print(f"Решта: {change_for_buyer} грн")
print(f"100 грн: {count_100}")
print(f"50 грн: {count_50}")
print(f"20 грн: {count_20}")
print(f"10 грн: {count_10}")
print(f"5 грн: {count_5}")
print(f"2 грн: {count_2}")
print(f"1 грн: {count_1}")

# Нотатки ментора:
# - // дає кількість купюр, % — те, що лишилось для менших номіналів
# - rest_for_buyer -> change_for_buyer: "решта" англійською — change
# ✅ TODO закрито (03_conditions_and_loops.py, задача 7 — Решта в касі 2.0):
#   цикл замість повторень + "Недостатньо коштів"
