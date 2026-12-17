"""Kitoblar, a'zolar va sonlarni saralash funksiyalari."""

BOOK_KEYS = ("title", "author", "year", "available")
MEMBER_KEYS = ("full_name", "member_id", "books_count")


def _normalize(value):
    """Matnni katta-kichik harf farqisiz solishtirish uchun tayyorlaydi."""
    if isinstance(value, str):
        return value.casefold()
    return value


def _check_key(key, allowed):
    if key not in allowed:
        raise ValueError(f"Noto'g'ri kalit: {key!r}. Mumkin: {', '.join(allowed)}")


def sort_books(books, key="title", reverse=False):
    """Kitoblarni bitta kalit bo'yicha saralab, yangi ro'yxat qaytaradi."""
    _check_key(key, BOOK_KEYS)
    filled = [b for b in books if getattr(b, key) is not None]
    empty = [b for b in books if getattr(b, key) is None]
    ordered = sorted(filled, key=lambda b: _normalize(getattr(b, key)), reverse=reverse)
    return ordered + empty  # None qiymatlar har doim oxirida


def sort_by_multiple(books, keys):
    """Bir nechta kalit bo'yicha saralaydi: avval keys[0], teng bo'lsa keys[1]..."""
    for key in keys:
        _check_key(key, BOOK_KEYS)
    def book_value(book):
        values = (getattr(book, k) for k in keys)
        # (True, None) har doim (False, qiymat) dan keyin turadi
        return tuple((v is None, _normalize(v)) for v in values)

    return sorted(books, key=book_value)


def sort_members(members, key="full_name", reverse=False):
    """A'zolarni saralab, yangi ro'yxat qaytaradi."""
    _check_key(key, MEMBER_KEYS)

    def member_value(member):
        if key == "books_count":
            return len(member.borrowed_isbns)
        return _normalize(getattr(member, key))

    return sorted(members, key=member_value, reverse=reverse)


def top_available(books, n=5):
    """Javonda eng ko'p nusxasi bor n ta kitobni qaytaradi."""
    if n < 0:
        raise ValueError("n manfiy bo'lmasligi kerak")
    return sort_books(books, key="available", reverse=True)[:n]


def my_sort(numbers):
    """Selection sort: har qadamda qolganlarning eng kichigini oldinga qo'yadi."""
    result = numbers.copy()
    for i in range(len(result)):
        smallest = i
        for j in range(i + 1, len(result)):
            if result[j] < result[smallest]:
                smallest = j
        result[i], result[smallest] = result[smallest], result[i]
    return result


def insertion_sort(numbers):
    """Insertion sort: har bir sonni chapdagi tartiblangan qismga joylaydi."""
    result = numbers.copy()
    for i in range(1, len(result)):
        current = result[i]
        j = i - 1
        while j >= 0 and result[j] > current:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


if __name__ == "__main__":
    import random
    import time

    print(my_sort([5, 2, 9, 1]))  # [1, 2, 5, 9]
    print(my_sort([]))            # []

    data = [random.randint(0, 10_000) for _ in range(1000)]
    for func in (my_sort, insertion_sort):
        start = time.perf_counter()
        func(data)
        print(f"{func.__name__}: {time.perf_counter() - start:.4f} s")