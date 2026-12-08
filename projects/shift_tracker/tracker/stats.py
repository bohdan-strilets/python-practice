from datetime import date, timedelta


def total(records):
    return sum(number for _, number in records)


def average(records):
    try:
        return total(records) / len(records)
    except ZeroDivisionError:
        return None


def median(records):
    try:
        sorted_records = sorted(count for _, count in records)
        number = len(records)
        mid = number // 2
        if number % 2 == 0:
            return (sorted_records[mid - 1] + sorted_records[mid]) / 2
        else:
            return sorted_records[mid]
    except IndexError:
        return None


def best_shift(records):
    try:
        return max(records, key=lambda record: record[1])
    except ValueError:
        return None


def last_days(records, days=1):
    today = date.today()
    start_date = today - timedelta(days)
    result = []

    for shift_date, number in records:
        if shift_date > start_date and shift_date <= today:
            result.append((shift_date, number))

    return result


if __name__ == "__main__":
    records = [
        (date(2026, 12, 1), 5400),
        (date(2026, 12, 2), 3150),
        (date(2026, 12, 3), 4200),
        (date(2026, 12, 5), 4800),
    ]

    print("total:", total(records))
    print("average:", average(records))
    print("best:", best_shift(records))
    print("median:", median(records))
    print("last_days:", last_days(records, 2))
    print("empty average:", average([]))
    print("empty median:", median([]))
    print("empty best:", best_shift([]))
    print("empty last_days:", last_days([], 2))
    print("empty total:", total([]))
