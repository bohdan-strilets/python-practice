"""
Python Core — collections, decimal, генератори, функціональне програмування
Практичні задачі на закріплення (8 задач, одна тема — кав'ярня)

Головні уроки теми:
  1. namedtuple — кортеж з іменами полів: order.product читається краще,
     ніж order[2].
  2. Counter і defaultdict — словники, де для нового ключа вже є значення
     (0, [], set()). Перевірки `if key in d` не потрібні. Назовні
     віддавати звичайний dict: defaultdict тихо створює ключ навіть при
     читанні.
  3. deque — швидкі операції з ОБОХ кінців; maxlen витісняє старі
     елементи. Зрізів немає, середина повільна.
  4. Decimal — тільки з рядка або int. Decimal(0.1) і Decimal(7 / 100)
     вже несуть float-похибку. Округлення до копійок — quantize.
  5. Генератор — одноразовий (Iterator). range — багаторазовий (Iterable).
     yield віддає САМ об'єкт, а не копію.
  6. Замикання — кожен виклик зовнішньої функції створює власні змінні.
     nonlocal — щоб змінити змінну зовнішньої функції.
  7. Декоратор — *args, **kwargs + @wraps. Порядок декораторів змінює
     поведінку: верхній загортає все, що під ним.
  8. Comprehensions замість map/filter з lambda; any/all — з генераторним
     виразом, без квадратних дужок.
"""

from collections import Counter, defaultdict, deque, namedtuple
from collections.abc import Callable, Iterable, Iterator
from decimal import ROUND_HALF_UP, Decimal
from functools import wraps

# Спільні дані для всіх задач
ROWS = [
    (1, "Olha", "кава", 2),
    (2, "Petro", "чай", 1),
    (3, "Olha", "круасан", 3),
    (4, "Iryna", "кава", 1),
    (5, "Petro", "круасан", 1),
    (6, "Iryna", "чай", 4),
]

ORDER_PRICES = {
    "кава": "12.50",
    "чай": "8.90",
    "круасан": "9.99",
    "какао": "11.35",
}

Order = namedtuple("Order", ["id", "customer", "product", "quantity"])


# =============================================================================
# ЗАДАЧА 1. Замовлення кав'ярні
# -----------------------------------------------------------------------------
# Теми: namedtuple, Counter, most_common
#   to_orders(rows) -> list[Order]
#   top_products(orders, n) -> n товарів за СУМАРНОЮ кількістю
#   show_orders(orders) — "#1 Olha: кава x2", поля тільки за іменем
# =============================================================================


def to_orders(rows: list[tuple]) -> list[Order]:
    return [Order(*row) for row in rows]


def top_products(orders: list[Order], n: int) -> list[tuple[str, int]]:
    count = Counter()
    for order in orders:
        count[order.product] += order.quantity
    return count.most_common(n)


def show_orders(orders: list[Order]) -> None:
    for order in orders:
        print(f"#{order.id} {order.customer}: {order.product} x{order.quantity}")


def run_task_1():
    orders = to_orders(ROWS)
    print(top_products(orders, 2))  # [('чай', 5), ('круасан', 4)]
    show_orders(orders)


# Що виправляли по ходу:
# - Counter(order.quantity for ...) рахував, скільки разів зустрічається
#   кожне ЧИСЛО -> [(1, 3), (2, 1)]. Треба ключ = товар, значення += quantity
# - закоментований варіант: `if order in sums` перевіряв весь Order, а не
#   назву товару; в else записувалась 1 замість quantity
# - Counter — словник, де для відсутнього ключа вже 0 -> перевірка не
#   потрібна: count[order.product] += order.quantity
# - Counter.update({...}) теж працює (ДОДАЄ, а не замінює, на відміну від
#   dict.update), але += коротше
# - "#1" — це order.id, а не номер з enumerate: після сортування чи
#   фільтрації вони розійдуться


# =============================================================================
# ЗАДАЧА 2. Групування
# -----------------------------------------------------------------------------
# Теми: defaultdict(list / int / set), повернення dict
#   products_by_customer -> клієнт: [товари]
#   total_by_customer    -> клієнт: сума одиниць
#   customers_by_product -> товар: {клієнти}
# =============================================================================


def products_by_customer(orders: list[Order]) -> dict[str, list[str]]:
    products_customer = defaultdict(list)
    for order in orders:
        products_customer[order.customer].append(order.product)
    return dict(products_customer)


def total_by_customer(orders: list[Order]) -> dict[str, int]:
    total_customer = defaultdict(int)
    for order in orders:
        total_customer[order.customer] += order.quantity
    return dict(total_customer)


def customers_by_product(orders: list[Order]) -> dict[str, set[str]]:
    customers_product = defaultdict(set)
    for order in orders:
        customers_product[order.product].add(order.customer)
    return dict(customers_product)


def run_task_2():
    orders = to_orders(ROWS)
    print(products_by_customer(orders))
    # {'Olha': ['кава', 'круасан'], 'Petro': ['чай', 'круасан'],
    #  'Iryna': ['кава', 'чай']}
    print(total_by_customer(orders))  # {'Olha': 5, 'Petro': 2, 'Iryna': 5}
    print(customers_by_product(orders))
    # {'кава': {'Olha', 'Iryna'}, 'чай': {'Petro', 'Iryna'},
    #  'круасан': {'Olha', 'Petro'}}


# Відповіді:
# 1. Чому dict, а не defaultdict: d["Andrii"] у defaultdict не падає, а
#    тихо СТВОРЮЄ ключ "Andrii": [] — навіть при читанні. Опечатка в ключі
#    перетворюється на сміттєвий запис. dict одразу кидає KeyError.
# 2. Фабрики: list -> [] під .append(); int -> 0 під +=; set -> set() під
#    .add(). Саме set, бо клієнт, що замовив товар двічі, має бути один раз.


# =============================================================================
# ЗАДАЧА 3. Черга на касі та історія
# -----------------------------------------------------------------------------
# Теми: deque, appendleft, popleft, pop, maxlen
#   add_vip(queue, order)        — VIP на початок черги
#   serve_next(queue, history)   — перше з черги в історію; порожньо -> None
#   undo_last(queue, history)    — останнє з історії назад на початок черги
# =============================================================================


def add_vip(queue: deque[Order], order: Order) -> None:
    queue.appendleft(order)


def serve_next(queue: deque[Order], history: deque[Order]) -> Order | None:
    if not queue:
        return None

    first_order = queue.popleft()
    history.append(first_order)
    return first_order


def undo_last(queue: deque[Order], history: deque[Order]) -> Order | None:
    if not history:
        return None

    last_order = history.pop()
    queue.appendleft(last_order)
    return last_order


def run_task_3():
    orders_queue = deque(to_orders(ROWS))
    orders_history = deque(maxlen=3)

    add_vip(orders_queue, Order(7, "Andrii", "какао", 1))

    served_ids = []
    for _ in range(5):
        order = serve_next(orders_queue, orders_history)
        if order is None:
            break
        served_ids.append(order.id)
    print(served_ids)  # [7, 1, 2, 3, 4]

    undo_last(orders_queue, orders_history)

    print([order.id for order in orders_history])  # [2, 3]
    print([order.id for order in orders_queue])  # [4, 5, 6]


# Що виправляли по ходу:
# - queue[0] — це peek: елемент лишався в черзі -> queue.popleft()
# - undo брав queue.pop() замість history.pop(); історія не змінювалась
# - undo має ПОВЕРТАТИ скасоване замовлення -> Order | None
# - len(queue) == 0 -> if not queue
# - VIP: orders[1] вже стояв у черзі (дубль) -> новий Order(7, ...)
# - comprehension з serve_next(...).id прибрано: падає на None, а побічні
#   ефекти (зміна черги) в comprehension не видно -> звичайний цикл
#   (і без # type: ignore — він ховав реальний ризик)
#
# maxlen=3: замовлення 7 і 1 витіснені з історії, тому undo їх не поверне.


# =============================================================================
# ЗАДАЧА 4. Чек
# -----------------------------------------------------------------------------
# Теми: Decimal з рядка, quantize, ROUND_HALF_UP
#   order_cost(order, prices) -> Decimal
#   make_receipt(orders, prices, discount_percent) -> subtotal / discount /
#   total; знижка спершу округлюється, потім віднімається
# =============================================================================


def order_cost(order: Order, prices: dict[str, str]) -> Decimal:
    price = prices[order.product]
    return Decimal(price) * order.quantity


def make_receipt(
    orders: list[Order], prices: dict[str, str], discount_percent: int
) -> dict[str, Decimal]:
    subtotal = Decimal(0)
    for order in orders:
        subtotal += order_cost(order, prices)

    discount = subtotal * (Decimal(discount_percent) / 100)
    fmt_discount = discount.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
    total = subtotal - fmt_discount

    return {"subtotal": subtotal, "discount": fmt_discount, "total": total}


def show_receipt(receipt: dict[str, Decimal]) -> None:
    print(f"subtotal: {receipt['subtotal']}")
    print(f"discount: -{receipt['discount']}")
    print("*" * 15)
    print(f"total: {receipt['total']}")


def run_task_4():
    receipt = make_receipt(to_orders(ROWS), ORDER_PRICES, 7)
    show_receipt(receipt)
    # subtotal: 121.96 / discount: -8.54 / total: 113.42


# Що виправляли по ходу:
# - Decimal(discount_percent / 100): ділення 7 / 100 відбувається ДО
#   Decimal -> float 0.07 з хвостом. Результат вийшов правильним лише
#   тому, що quantize відрізав хвіст -> Decimal(discount_percent) / 100
# - Decimal(discount) — discount уже Decimal; Decimal * int — можна
#   напряму, без Decimal(order.quantity)
# - recipe (рецепт) -> receipt (чек)
#
# Чому float неточний: 0.1 чи 9.99 неможливо точно записати двійковим
# дробом — так само як 1/3 десятковим (0.333...).
#
# TODO:
# - порахувати subtotal через float і вивести без округлення — побачити
#   похибку на власні очі
# - print(Decimal(9.99)) vs print(Decimal("9.99"))


# =============================================================================
# ЗАДАЧА 5. Читання замовлень з файлу
# -----------------------------------------------------------------------------
# Теми: генератори, yield, Iterator vs Iterable, вичерпання генератора
#   read_orders(lines)       — Order по одному, без порожніх і "#"-рядків
#   big_orders(orders, min)  — тільки quantity >= min
#   batches(items, size)     — списки по size, останній може бути коротшим
# =============================================================================

ORDER_LINES = [
    "# id;customer;product;quantity",
    "1;Olha;кава;2",
    "",
    "2;Petro;чай;1",
    "3;Olha;круасан;3",
    "4;Iryna;кава;1",
    "5;Petro;круасан;1",
    "6;Iryna;чай;4",
]


def read_orders(lines: Iterable[str]) -> Iterator[Order]:
    for row in lines:
        cleaned_row = row.strip()
        if not cleaned_row or cleaned_row.startswith("#"):
            continue
        order_id, customer, product, quantity = cleaned_row.split(";")
        yield Order(int(order_id), customer, product, int(quantity))


def big_orders(orders: Iterable[Order], min_qty: int) -> Iterator[Order]:
    for order in orders:
        if order.quantity >= min_qty:
            yield order


def batches(items: Iterable[Order], size: int) -> Iterator[list[Order]]:
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def run_task_5():
    print([order.id for order in big_orders(read_orders(ORDER_LINES), 2)])
    # [1, 3, 6]
    for batch in batches(read_orders(ORDER_LINES), 4):
        print([order.id for order in batch])
    # [1, 2, 3, 4]
    # [5, 6]

    gen = read_orders(ORDER_LINES)
    print(len(list(gen)), len(list(gen)))  # 6 0

    numbers = range(6)
    print(len(list(numbers)), len(list(numbers)))  # 6 6


# Що виправляли по ходу:
# - [int(part) ... if part.isdigit()] викидав ім'я і товар -> Order(1, 2)
#   -> TypeError. Розпакування у 4 змінні, int тільки для id і quantity
# - strip() ДО перевірки на порожній рядок, інакше "   " проходить
# - id -> order_id (id — вбудована функція)
# - batches: yield після циклу без умови -> зайвий [] коли кількість
#   ділиться на size; yield всередині циклу -> одні й ті самі списки
#   по кілька разів (yield віддає сам об'єкт, який далі наповнюється)
# - новий список batch = [], а не .clear() — з тієї ж причини
# - типи: Iterable на вході (список, файл, генератор), Iterator на виході
#
# Відповідь: генератор — одноразовий: дійшов до кінця і там лишається.
# Новий виклик read_orders(...) створює НОВИЙ генератор. range — об'єкт-
# послідовність (Iterable), при кожному переборі починає спочатку.


# =============================================================================
# ЗАДАЧА 6. Лічильник і націнки
# -----------------------------------------------------------------------------
# Теми: замикання, nonlocal, каррінг, словник функцій
#   make_order_counter(start) -> next_id(): start, start+1, ...
#   markup(percent) -> функція(ціна-рядок) -> Decimal з націнкою
# =============================================================================


def make_order_counter(start: int) -> Callable[[], int]:
    counter = start - 1

    def next_id() -> int:
        nonlocal counter
        counter += 1
        return counter

    return next_id


def markup(percent: int) -> Callable[[str], Decimal]:
    def calculate_extra_price(price: str) -> Decimal:
        decimal_price = Decimal(price)
        decimal_percent = Decimal(percent)
        extra = decimal_price * (decimal_percent / 100)
        fmt_extra = extra.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return fmt_extra + decimal_price

    return calculate_extra_price


PRICING = {
    "hall": markup(0),
    "delivery": markup(15),
    "night": markup(25),
}


def run_task_6():
    first_counter = make_order_counter(100)
    second_counter = make_order_counter(1)
    print(first_counter(), first_counter(), second_counter(), first_counter())
    # 100 101 1 102

    for mode, calculate_extra in PRICING.items():
        print(f"{mode}: {calculate_extra('12.50')}")
    # hall: 12.50 / delivery: 14.38 / night: 15.63


# Що виправляли по ходу:
# - цикл перебирав ключі: markup("hall") + функцію не викликали ->
#   друкувався <function ...>
# - у словнику лежали числа -> функції markup(15) тощо (суть каррінгу:
#   відсоток «замикається» один раз)
# - повертався лише розмір націнки (1.88) -> ціна + націнка (14.38)
# - Callable[str, Decimal] -> Callable[[str], Decimal]
# - extra -> PRICING (там функції, а не надбавки); .values() -> .items()
#
# Відповіді:
# 1. Кожен виклик make_order_counter створює власний counter — два
#    незалежні замикання, тому лічильники одне одного не бачать.
# 2. Без nonlocal: UnboundLocalError. counter += 1 — присвоєння -> Python
#    вважає counter локальною змінною next_id, а локальної ще немає.
#
# TODO:
# - перевірити 14.375 і 15.625 з ROUND_HALF_EVEN


# =============================================================================
# ЗАДАЧА 7. Логер і кеш
# -----------------------------------------------------------------------------
# Теми: декоратори, *args / **kwargs, @wraps, кеш у замиканні, порядок
#   log_call — "→ get_price('кава')" / "← get_price = 12.50"
#   cache    — повторний виклик з тими самими args не викликає функцію
# =============================================================================


def log_call(func):
    @wraps(func)
    def logger(*args, **kwargs):
        func_name = func.__name__
        args_part = [f"{item!r}" for item in args]
        kwargs_part = [f"{key}={value!r}" for key, value in kwargs.items()]
        args_str = ", ".join([*args_part, *kwargs_part])

        print(f"→ {func_name}({args_str})")
        result = func(*args, **kwargs)
        print(f"← {func_name} = {result}")
        return result

    return logger


def cache(func):
    storage = {}

    @wraps(func)
    def caching(*args):
        if args in storage:
            return storage[args]

        result = func(*args)
        storage[args] = result
        return result

    return caching


@log_call
@cache
def get_price(product: str) -> Decimal:
    print(f"   ...шукаю ціну для {product}")
    return Decimal(ORDER_PRICES[product])


def run_task_7():
    get_price("кава")
    print("---")
    get_price("кава")
    print(get_price.__name__)  # get_price


# @log_call над @cache:          @cache над @log_call:
#   → get_price('кава')            → get_price('кава')
#      ...шукаю ціну для кава         ...шукаю ціну для кава
#   ← get_price = 12.50            ← get_price = 12.50
#   ---                            ---
#   → get_price('кава')            (нічого)
#   ← get_price = 12.50
#
# Відповідь: верхній декоратор загортає все, що під ним. Коли cache
# зверху і результат уже є, він повертає його одразу — до логера справа
# не доходить. log_call зверху -> логуються всі виклики (і з кешу);
# cache зверху -> тільки реальні обчислення.
#
# Що виправляли по ходу:
# - log_call приймав лише *args -> + **kwargs
# - вивід get_price('кава',) (кортеж) -> рядок з repr кожного аргументу
#   і key=value, склеєний через ", ".join
# - else після return у cache прибрано
#
# TODO:
# - get_price(product="кава") падає: caching(*args) не приймає kwargs.
#   Ланцюжок працює настільки, наскільки його найслабша ланка


# =============================================================================
# ЗАДАЧА 8. Comprehensions, map / filter, any / all
# =============================================================================


def run_task_8():
    orders = to_orders(ROWS)

    price_table = {name: Decimal(price) for name, price in ORDER_PRICES.items()}
    print(price_table)

    big_order_ids = [order.id for order in orders if order.quantity >= 2]
    print(big_order_ids)  # [1, 3, 6]

    coffee_customers = {order.customer for order in orders if order.product == "кава"}
    print(coffee_customers)  # {'Olha', 'Iryna'}

    cost_by_id = {order.id: order_cost(order, ORDER_PRICES) for order in orders}
    print(cost_by_id)  # 25.00, 8.90, 29.97, 12.50, 9.99, 35.60

    total_quantity = sum(map(lambda order: order.quantity, orders))  # noqa: C417
    print(total_quantity)  # 12

    petro_ids_filter = list(  # noqa: C417
        map(
            lambda order: order.id,
            filter(lambda order: order.customer == "Petro", orders),
        )
    )
    petro_ids = [order.id for order in orders if order.customer == "Petro"]
    print(petro_ids_filter, petro_ids)  # [2, 5] [2, 5]

    has_big_order = any(order.quantity > 3 for order in orders)
    all_products_priced = all(order.product in ORDER_PRICES for order in orders)
    all_double_or_more = all(order.quantity >= 2 for order in orders)
    print(has_big_order, all_products_priced, all_double_or_more)  # True True False


# Comprehension читається легше за filter + map з lambda — це й підказує
# правило лінтера C417 (flake8-comprehensions).
#
# Що виправляли по ходу:
# - однолітерні назви d, l, s, r, m, f, j, n, h, k -> назви за змістом
#   (l ще й заборонена PEP 8, E741: схожа на 1)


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
            run_task_6,
            run_task_7,
            run_task_8,
        ),
        1,
    ):
        print(f"\n--- Задача {number} ---")
        task()
