from datetime import date

from rich.console import Console
from rich.table import Table

from tracker.stats import average, best_shift, median, total

console = Console()


def format_number(num, decimal=False):
    if num is None:
        return "-"

    formatted_str = f"{num:_.1f}" if decimal else f"{num:_}"
    return formatted_str.replace("_", " ")


def format_date(d):
    return d.strftime("%d.%m.%Y")


def show_records(records):
    table = Table(title="Production")

    table.add_column("№", justify="center", min_width=5)
    table.add_column("Дата", justify="left", min_width=20)
    table.add_column("Аркуші", justify="right", min_width=10)

    if not records:
        table.add_row("-", "Журнал порожній", "-", style="yellow")

    best = best_shift(records)
    for i, shift_info in enumerate(records, 1):
        shift_date, count = shift_info
        formatted_date = format_date(shift_date)
        table.add_row(
            str(i),
            formatted_date,
            format_number(count),
            style="green" if best == shift_info else None,
        )

    console.print(table)


def show_stats(records):
    table = Table(title="Statistics")

    table.add_column("Тип", justify="left", style="green", min_width=19)
    table.add_column("Значення", justify="left", style="cyan", min_width=19)

    table.add_row("Сума", format_number(total(records)))
    table.add_row("В середньому", format_number(average(records), decimal=True))
    table.add_row("Медіана", format_number(median(records), decimal=True))

    best = best_shift(records)
    if best:
        best_date = format_date(best[0])
        best_count = format_number(best[1])
        table.add_row("Найкраща зміна", f"{best_date} - {best_count}")
    else:
        table.add_row("Найкраща зміна", "-")

    console.print(table)


if __name__ == "__main__":
    records = [
        (date(2026, 12, 1), 5400),
        (date(2026, 12, 2), 3150),
        (date(2026, 12, 3), 4200),
        (date(2026, 12, 4), 6800),
        (date(2026, 12, 5), 800),
        (date(2026, 12, 6), 1001),
        (date(2026, 12, 7), 999),
        (date(2026, 12, 8), 0),
    ]

    show_records(records)
    show_stats(records)
    show_records([])
    show_stats([])
