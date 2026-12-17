"""Statistika. Mas'ul: Risolat (vazifalar/10_risolat_stats.md)"""


def _clean_author(author):
    """Muallif nomidagi ortiqcha probellarni tozalaydi."""
    return " ".join(str(author).strip().split())


def count_titles(books):
    """Nechta xil nomdagi kitob borligini qaytaradi."""
    return len(books)


def count_copies(books):
    """Barcha kitoblarning jami nusxalari sonini qaytaradi."""
    return sum(book.copies for book in books)


def count_available(books):
    """Hozir javonda mavjud nusxalar sonini qaytaradi."""
    return sum(book.available for book in books)


def count_borrowed(books):
    """Hozir o'quvchilarda turgan nusxalar sonini qaytaradi."""
    return sum(book.copies - book.available for book in books)


def books_per_author(books):
    """Har bir muallifning nechta nomdagi kitobi borligini dict ko'rinishida qaytaradi."""
    counts = {}
    display_names = {}

    for book in books:
        cleaned = _clean_author(book.author)
        key = cleaned.lower()
        if key not in display_names:
            display_names[key] = cleaned
        elif display_names[key].islower() and not cleaned.islower():
            display_names[key] = cleaned
        counts[key] = counts.get(key, 0) + 1

    return {display_names[key]: count for key, count in counts.items()}


def top_authors(books, n=3):
    """Eng ko'p kitobi bor n ta muallifni (muallif, soni) ro'yxati sifatida qaytaradi."""
    if n <= 0 or not books:
        return []
    author_counts = books_per_author(books)
    ranked = sorted(
        author_counts.items(),
        key=lambda item: (-item[1], item[0].lower()),
    )
    return ranked[:n]


def average_year(books):
    """Kitoblarning o'rtacha nashr yilini (butun son) qaytaradi, bo'sh bo'lsa None."""
    if not books:
        return None
    return round(sum(book.year for book in books) / len(books))


def oldest_book(books):
    """Eng eski kitobni qaytaradi, ro'yxat bo'sh bo'lsa None."""
    if not books:
        return None
    return min(books, key=lambda book: book.year)


def newest_book(books):
    """Eng yangi kitobni qaytaradi, ro'yxat bo'sh bo'lsa None."""
    if not books:
        return None
    return max(books, key=lambda book: book.year)


def books_by_decade(books):
    """Kitoblarni o'nyilliklar bo'yicha hisoblab dict qaytaradi."""
    decades = {}
    for book in books:
        decade = (book.year // 10) * 10
        decades[decade] = decades.get(decade, 0) + 1
    return dict(sorted(decades.items()))


def summary(books):
    """Kutubxona kitoblari bo'yicha umumiy statistika lug'atini qaytaradi."""
    leaders = top_authors(books, n=1)
    top_author = leaders[0][0] if leaders else None
    return {
        "titles": count_titles(books),
        "copies": count_copies(books),
        "available": count_available(books),
        "borrowed": count_borrowed(books),
        "top_author": top_author,
    }
