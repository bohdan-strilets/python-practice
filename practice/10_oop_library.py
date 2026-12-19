"""
Python Core — ООП: основи та розширене ООП
Міні-проєкт «Бібліотека» (5 задач, кожна наступна розширює попередню)

Головні уроки теми:
  1. @dataclass генерує __init__, __repr__ і __eq__. Поле без значення за
     замовчуванням не може стояти після поля зі значенням: це ті самі
     параметри __init__. Змінюване значення за замовчуванням (list, dict)
     dataclass не дозволяє — для нього field(default_factory=list).
  2. field() працює ТІЛЬКИ всередині @dataclass. У звичайному __init__
     просто self._books = [] — тіло __init__ виконується для кожного
     об'єкта окремо, тож список не буде спільним.
  3. Власні винятки — ієрархія від одного базового (LibraryError).
     Нащадок сам складає зрозуміле повідомлення і передає його в
     super().__init__(...). except LibraryError ловить лише помилки
     бібліотеки, а не все підряд, як except Exception.
  4. Інкапсуляція: _books — захищене поле. Назовні віддавати копію,
     а не сам список. Копія поверхнева: книги в ній ті самі об'єкти.
  5. Агрегація: книги створюються поза бібліотекою і живуть без неї.
     Композиція — якщо «ціле» саме створює «частини» і володіє ними.
  6. UserList: зріз, + і copy() повертають ТВІЙ клас, а підклас list —
     звичайний list (і методи зникають). Тому працюють ланцюжки:
     books.by_status(...).sorted_by_year().
  7. Поліморфізм і качина типізація: print_report не знає, який
     експортер отримав, — головне, щоб був метод export. typing.Protocol
     описує цей інтерфейс без наслідування (структурна типізація).
     Python анотацію не перевіряє — це робить mypy / IDE ДО запуску.
  8. super() веде до НАСТУПНОГО класу в MRO об'єкта, а не до «батька».
     Тому в AudioEBook ланцюжок EBook -> AudioBook -> Book збирає і
     хвилини, і мегабайти.
"""

from __future__ import annotations

from collections import UserList
from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol


# =============================================================================
# ЗАДАЧА 1. Книга і її статус
# -----------------------------------------------------------------------------
# Теми: Enum, auto(), @dataclass, значення за замовчуванням
#   BookStatus — AVAILABLE / ISSUED / LOST
#   Book(title, author, year, status=AVAILABLE)
#   info() -> "Назва — Автор (рік) [СТАТУС]"
# =============================================================================


class BookStatus(Enum):
    AVAILABLE = auto()
    ISSUED = auto()
    LOST = auto()


@dataclass
class Book:
    title: str
    author: str
    year: int
    status: BookStatus = BookStatus.AVAILABLE

    def info(self) -> str:
        return f"{self.title} — {self.author} ({self.year}) [{self.status.name}]"


def make_books() -> list[Book]:
    return [
        Book("1984", "Джордж Орвелл", 1949),
        Book("Квіти для Елджернона", "Деніел Кіз", 1966, BookStatus.ISSUED),
        Book("Дюна", "Френк Герберт", 1965),
        Book("451 градус за Фаренгейтом", "Рей Бредбері", 1953),
        Book("Майстер і Маргарита", "Михайло Булгаков", 1967),
        Book("Тіні забутих предків", "Михайло Коцюбинський", 1911),
    ]


def run_task_1():
    book_1, book_2, *_ = make_books()
    print(book_1)  # Book(title='1984', ..., status=<BookStatus.AVAILABLE: 1>)
    print(book_2)
    print(book_1.info())  # 1984 — Джордж Орвелл (1949) [AVAILABLE]
    print(book_2.info())  # Квіти для Елджернона — Деніел Кіз (1966) [ISSUED]


# Що виправляли по ходу:
# - info() без анотації -> -> str: одразу видно, що метод повертає, а не друкує
# - print(book) показує осмислений текст, бо @dataclass згенерував __repr__
# - поле зі значенням за замовчуванням ПЕРЕД полем без нього ->
#   TypeError: non-default argument follows default argument
# - tags: list = [] у dataclass -> ValueError: mutable default;
#   правильно field(default_factory=list)


# =============================================================================
# ЗАДАЧА 2. Бібліотека і власні винятки
# -----------------------------------------------------------------------------
# Теми: ієрархія винятків, захищене поле, агрегація
#   LibraryError -> BookNotFoundError, BookNotAvailableError, BookNotIssuedError
#   Library: add_book, find_book, issue_book, return_book, available_books
# =============================================================================


class LibraryError(Exception):
    def __init__(self, message="Стандартна помилка бібліотеки"):
        self.message = message
        super().__init__(self.message)


class BookNotFoundError(LibraryError):
    def __init__(self, title):
        self.message = f"Книгу з назвою '{title}' не знайдено"
        super().__init__(self.message)


class BookNotAvailableError(LibraryError):
    def __init__(self, title):
        self.message = f"Книга з назвою '{title}' недоступна"
        super().__init__(self.message)


class BookNotIssuedError(LibraryError):
    def __init__(self, title):
        self.message = f"Неможливо повернути книгу '{title}': вона не видана"
        super().__init__(self.message)


class Library:
    def __init__(self, name: str):
        self.name = name
        self._books = BookCollection()

    def add_book(self, book: Book) -> None:
        self._books.append(book)

    def find_book(self, title: str) -> Book:
        book = next((book for book in self._books if book.title == title), None)
        if book is None:
            raise BookNotFoundError(title)
        return book

    def issue_book(self, title: str) -> None:
        book = self.find_book(title)
        if book.status != BookStatus.AVAILABLE:
            raise BookNotAvailableError(title)
        book.status = BookStatus.ISSUED

    def return_book(self, title: str) -> None:
        book = self.find_book(title)
        if book.status != BookStatus.ISSUED:
            raise BookNotIssuedError(title)
        book.status = BookStatus.AVAILABLE

    def available_books(self) -> BookCollection:
        return self._books.by_status(BookStatus.AVAILABLE)

    def books_by_author(self, author: str) -> BookCollection:
        return self._books.by_author(author)

    def get_all_books(self) -> BookCollection:
        return BookCollection(self._books)


def make_library(books: list[Book]) -> Library:
    library = Library("MyLibrary")
    for book in books:
        library.add_book(book)
    return library


def run_task_2():
    library = make_library(make_books())

    try:
        library.issue_book("Дюна")
        library.issue_book("Дюна")
    except LibraryError as e:
        print(e)  # Книга з назвою 'Дюна' недоступна
    try:
        library.find_book("Квіти леопольда")
    except LibraryError as e:
        print(e)  # Книгу з назвою 'Квіти леопольда' не знайдено
    try:
        library.return_book("Тіні забутих предків")
    except LibraryError as e:
        print(e)  # Неможливо повернути книгу 'Тіні забутих предків': вона не видана

    print("Available books:")
    print(library.available_books().info())


# Зв'язок Library -> Book — АГРЕГАЦІЯ: книги створюються поза бібліотекою
# і передаються в add_book готовими. Композиція була б, якби
# add_book(title, author, year) сам створював Book.
#
# Що виправляли по ходу:
# - field(default_factory=list) у звичайному __init__ повертав об'єкт Field
#   -> AttributeError на append. Звичайний [] у __init__ безпечний
# - next() без default кидав StopIteration, до `if not book` не доходило
#   -> next(..., None) і `is None`
# - нащадки винятків без super().__init__ -> порожній print(e);
#   потім передавали лише назву -> повідомлення було просто "Дюна"
# - обидва виклики в одному try -> друга помилка не виконувалась
# - (print(...) for ...) — лінивий генератор, нічого не друкував -> for
# - BookNotIssuedError спершу казав «вже видана» — протилежне до правди


# =============================================================================
# ЗАДАЧА 3. Колекція книг через UserList
# -----------------------------------------------------------------------------
# Теми: UserList, методи, що повертають свій клас, ланцюжки, копія
#   BookCollection: by_author, by_status, sorted_by_year, info
#   Library: _books = BookCollection(), books_by_author, get_all_books
# =============================================================================


class BookCollection(UserList):
    def by_author(self, author: str) -> BookCollection:
        return self.__class__(book for book in self.data if book.author == author)

    def by_status(self, status: BookStatus) -> BookCollection:
        return self.__class__(book for book in self.data if book.status == status)

    def sorted_by_year(self) -> BookCollection:
        return self.__class__(sorted(self.data, key=lambda x: x.year))

    def info(self) -> str:
        book_list = [book.info() for book in self.data]
        return "\n".join(book_list)


def run_task_3():
    library = make_library(make_books())
    library.issue_book("Дюна")

    print("Books by author:")
    print(library.books_by_author("Михайло Булгаков").info())

    print("All books sorted by year:")
    print(library.get_all_books().sorted_by_year().info())

    print("Available books sorted by year:")
    print(library.available_books().sorted_by_year().info())

    print(type(library.get_all_books()[:2]))  # <class '__main__.BookCollection'>


# Що виправляли по ходу:
# - sorted(self.data[:]) — зайва копія, sorted() і так повертає новий список
# - звернення ззовні до library._books -> публічний get_all_books()
#   з КОПІЄЮ: append / clear ззовні не зачеплять бібліотеку
# - info() з return усередині циклу повертав лише першу книгу
#   -> список рядків + "\n".join
#
# Навіщо UserList, а не list: у підкласу list зріз [:2] повертає звичайний
# list, і .by_status() на ньому падає з AttributeError.


# =============================================================================
# ЗАДАЧА 4. Поліморфізм, качина типізація і Protocol
# -----------------------------------------------------------------------------
# Теми: typing.Protocol, качина типізація, структурна типізація
#   Exporter(Protocol).export(books) -> str
#   TextExporter, CsvExporter, MarkdownExporter — БЕЗ наслідування
#   print_report(exporter, books, title)
# =============================================================================


class Exporter(Protocol):
    def export(self, books: BookCollection) -> str: ...


class TextExporter:
    def export(self, books: BookCollection) -> str:
        rows = [f"{index}. {book.info()}" for index, book in enumerate(books, 1)]
        return "\n".join(rows)


class CsvExporter:
    def export(self, books: BookCollection) -> str:
        rows = ["title,author,year,status"]
        for book in books:
            rows.append(f"{book.title},{book.author},{book.year},{book.status.name}")
        return "\n".join(rows)


class MarkdownExporter:
    def export(self, books: BookCollection) -> str:
        rows = ["| Title | Author | Year | Status |", "|---|---|---|---|"]
        for book in books:
            rows.append(
                f"| {book.title} | {book.author} | {book.year} | {book.status.name} |"
            )
        return "\n".join(rows)


def print_report(exporter: Exporter, books: BookCollection, title: str) -> None:
    print(title)
    print(exporter.export(books))


def run_task_4():
    library = make_library(make_books())
    all_books_by_year = library.get_all_books().sorted_by_year()

    exporters = [
        (TextExporter(), "Text exporter"),
        (CsvExporter(), "CSV exporter"),
        (MarkdownExporter(), "Markdown exporter"),
    ]
    for exporter_entity, title in exporters:
        print_report(exporter_entity, all_books_by_year, title)


# print_report("hello", ...) падає НЕ на виклику, а всередині функції:
# AttributeError: 'str' object has no attribute 'export'. mypy спіймав би це
# до запуску: incompatible type "str"; expected "Exporter".
#
# Що виправляли по ходу:
# - у списку лежали класи TextExporter, а не екземпляри TextExporter()
#   -> через клас Python не підставляє self, books потрапляв у self
# - змінна з назвою str перекривала вбудований тип -> rows
# - {book.status} давав BookStatus.AVAILABLE -> .name
# - тіло методу в Protocol — `...` (Ellipsis), а не рядок "..."


# =============================================================================
# ЗАДАЧА 5. Наслідування, super() і MRO
# -----------------------------------------------------------------------------
# Теми: наслідування dataclass, kw_only, super(), множинне наслідування, MRO
#   EBook(Book) + file_size_mb, AudioBook(Book) + duration_min
#   AudioEBook(EBook, AudioBook) — без власного info()
# =============================================================================


@dataclass(kw_only=True)
class EBook(Book):
    file_size_mb: float

    def info(self) -> str:
        return f"{super().info()} · {self.file_size_mb} MB"


@dataclass(kw_only=True)
class AudioBook(Book):
    duration_min: int

    def info(self) -> str:
        return f"{super().info()} · {self.duration_min} хв"


@dataclass(kw_only=True)
class AudioEBook(EBook, AudioBook):
    pass


def run_task_5():
    books = make_books()
    books.append(
        EBook(title="Марсіянин", author="Енді Вейр", year=2011, file_size_mb=3.1)
    )
    books.append(
        AudioBook(
            title="Гаррі Поттер і філософський камінь",
            author="Джоан Роулінг",
            year=1997,
            duration_min=498,
        )
    )
    books.append(
        AudioEBook(
            title="Відьмак. Останнє бажання",
            author="Анджей Сапковський",
            year=1993,
            file_size_mb=3.8,
            duration_min=615,
        )
    )
    library = make_library(books)

    print(AudioEBook.mro())
    # [AudioEBook, EBook, AudioBook, Book, object]

    all_books_by_year = library.get_all_books().sorted_by_year()
    for exporter_entity, title in [
        (TextExporter(), "Text exporter"),
        (CsvExporter(), "CSV exporter"),
        (MarkdownExporter(), "Markdown exporter"),
    ]:
        print_report(exporter_entity, all_books_by_year, title)


# Без kw_only нове обов'язкове поле стоїть після status зі значенням за
# замовчуванням -> TypeError. kw_only робить поля нащадка лише іменованими,
# тож порядок не важливий, але передавати їх треба тільки за назвою.
#
# AudioEBook.info(): EBook.info -> super() -> AudioBook.info (наступний у MRO,
# а не Book!) -> super() -> Book.info. Тому «· 615 хв» стоїть ПЕРЕД «· 3.8 MB»:
# EBook дописує своє останнім.
#
# Експортери не змінювали: нові книги — нащадки Book з тими самими полями.
# TextExporter показує розмір і тривалість, бо викликає поліморфний info();
# CSV і Markdown складають рядок із полів самі.


# =============================================================================
# Запуск усіх задач
# =============================================================================

if __name__ == "__main__":
    for number, task in enumerate(
        (
            run_task_1,
            run_task_2,
            run_task_3,
            run_task_4,
            run_task_5,
        ),
        1,
    ):
        print(f"\n--- Задача {number} ---")
        task()
