# =============== Models


MODELS_MESSAGES = {
    "amount_is_float": "Сума не може бути float, передай рядок, наприклад '45.50'. Отримано: {value}",
    "amount_not_number": "Сума має бути числом, отримано: {value}",
    "amount_not_finite": "Сума має бути звичайним числом, отримано: {value}",
    "amount_not_positive": "Сума має бути більшою за 0, отримано: {value}",
    "category_income_only": "Категорія '{value}' доступна тільки для доходів",
}


# =============== Collection


COLLECTION_MESSAGES = {
    "bad_transaction": "Додати можна тільки Transaction, отримано: {value}",
    "bad_month": "Місяць має бути у форматі РРРР-ММ, отримано: {value}",
    "empty_list": "Транзакцій немає",
}


# =============== reports


REPORTS_MESSAGES = {
    "n_not_positive": "Кількість має бути більшою за 0, отримано: {value}",
    "summary": (
        "Звіт за {month}\n"
        "Доходи: {income}\n"
        "Витрати: {expense}\n"
        "Баланс: {balance}\n"
        "Заощаджено: {savings}"
    ),
    "empty_report": "Транзакцій за {value} немає",
}
CATEGORIES_TABLE_HEADERS = ("Категорія", "Витрачено")
CATEGORIES_TABLE_TITLE = "Витрати за категоріями"
TOP_TABLE_TITLE = "Найбільші витрати"


# =============== Limits


LIMITS_MESSAGES = {
    "salary_limit": "Ліміт не можна встановити на категорію '{value}', бо це дохід",
    "limit_not_found": "Ліміту для категорії '{value}' немає",
    "empty_limits": "Лімітів немає",
}


# =============== Import


IMPORT_MESSAGES = {
    "bad_line": "Неправильний формат рядка: {value}",
    "file_not_found": "Файл виписки не знайдено: {value}",
    "line_error": "Рядок {number}: {error}",
}


# =============== Storage


STORAGE_MESSAGES = {
    "damaged_file": "Пошкоджений файл {value}",
    "incorrect_entry": "Некоректний запис {value}",
}


# =============== Export


EXPORT_MESSAGES = {
    "unknown_format": "Невідомий формат: {value}",
}


# =============== CLI


CLI_MESSAGES = {
    "added": "Додано: {value}",
    "limit_set": "Ліміт для '{category}': {amount}",
    "limit_removed": "Ліміт для '{value}' видалено",
    "imported": "Імпортовано: {count}, пропущено дублікатів: {skipped}",
    "exported": "Експортовано: {value}",
    "backed_up": "Резервну копію створено: {value}",
}


# =============== Display


TABLE_HEADERS = ("Дата", "Сума", "Категорія", "Опис")
TABLE_TITLE = "Транзакції"
LIMITS_TABLE_HEADERS = ("Категорія", "Ліміт", "Витрачено", "Залишок", "Використано")
LIMITS_TABLE_TITLE = "Ліміти за {value}"


# =============== Backup


BACKUP_MESSAGES = {
    "no_data": "Немає даних для резервної копії: {value}",
}
