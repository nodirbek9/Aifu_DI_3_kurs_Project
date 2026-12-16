"""Kutubxona qidiruv xizmati.

Barcha funksiyalar kitoblar ro'yxatini parametr sifatida oladi va mos
kelganlarini YANGI ro'yxat qilib qaytaradi. Asl ro'yxat o'zgarmaydi,
hech qanday faylga yoki storage'ga murojaat qilinmaydi.

Kitob obyektida `title`, `author`, `year`, `isbn` atributlari bo'lishi kerak.
"""

import difflib

__all__ = [
    "search_by_title",
    "search_by_author",
    "search_by_year",
    "find_by_isbn",
    "search",
    "search_many",
]


# --------------------------------------------------------------------------
# Yordamchi funksiyalar
# --------------------------------------------------------------------------

def _clean(text):
    """Matnni probellardan tozalab, kichik harfga o'tkazadi (None -> "")."""
    if text is None:
        return ""
    return str(text).strip().lower()


def _clean_isbn(isbn):
    """ISBN dan chiziqcha va probellarni olib tashlaydi."""
    return _clean(isbn).replace("-", "").replace(" ", "")


def _text_match(value, text, fuzzy=False):
    """`value` ichida `text` qatnashganmi (katta-kichik harf farqsiz).

    `fuzzy=True` bo'lsa, so'zlar bo'yicha taxminiy moslik ham tekshiriladi
    (masalan "navoy" -> "Navoiy").
    """
    value = _clean(value)
    if text in value:
        return True
    if not fuzzy:
        return False
    words = value.split()
    return bool(difflib.get_close_matches(text, words, n=1, cutoff=0.75))


def _isbn_match(book_isbn, isbn_text):
    """ISBN ichida qidiruv matni qatnashganmi (chiziqchalarsiz)."""
    return isbn_text in _clean_isbn(book_isbn)


def _in_year_range(year, start, end):
    """Yil [start, end] oralig'ida ekanini tekshiradi (None - chegara yo'q)."""
    if year is None:
        return False
    if start is not None and year < start:
        return False
    if end is not None and year > end:
        return False
    return True


# --------------------------------------------------------------------------
# Asosiy qidiruv funksiyalari
# --------------------------------------------------------------------------

def search_by_title(books, text, fuzzy=False):
    """Nomida `text` qatnashgan kitoblarni qaytaradi."""
    text = _clean(text)
    if not text:
        return list(books)
    return [b for b in books if _text_match(b.title, text, fuzzy)]


def search_by_author(books, text, fuzzy=False):
    """Muallifi bo'yicha qidiradi. `fuzzy=True` bo'lsa xato yozuvga ham chidamli."""
    text = _clean(text)
    if not text:
        return list(books)
    return [b for b in books if _text_match(b.author, text, fuzzy)]


def search_by_year(books, start, end=None):
    """`end` berilmasa aynan `start` yilidagi, berilsa [start, end] oralig'idagi kitoblar."""
    if end is None:
        end = start
    return [b for b in books if _in_year_range(b.year, start, end)]


def find_by_isbn(books, isbn):
    """ISBN bo'yicha bitta kitobni qaytaradi, topilmasa None.

    Chiziqchalar va probellar farq qilmaydi ("978-0-13" == "978013").
    """
    target = _clean_isbn(isbn)
    if not target:
        return None
    for b in books:
        if _clean_isbn(b.isbn) == target:
            return b
    return None


def search(books, query, fuzzy=False):
    """Umumiy qidiruv: nomi, muallifi yoki ISBN'ida `query` qatnashgan kitoblar."""
    text = _clean(query)
    if not text:
        return list(books)
    isbn_text = _clean_isbn(query)
    result = []
    for b in books:
        if (
            _text_match(b.title, text, fuzzy)
            or _text_match(b.author, text, fuzzy)
            or (isbn_text and _isbn_match(b.isbn, isbn_text))
        ):
            result.append(b)
    return result


_ALLOWED_FILTERS = {
    "title", "author", "isbn", "year", "year_from", "year_to", "fuzzy",
}


def search_many(books, **filters):
    """Bir nechta shart bilan qidiradi (hammasi bir vaqtda bajarilishi kerak).

    Mumkin bo'lgan shartlar:
        title, author  - matn bo'yicha (qismi qatnashsa yetarli)
        isbn           - ISBN (chiziqchalarsiz, qismi qatnashsa yetarli)
        year           - aynan shu yil
        year_from      - shu yildan boshlab (kiradi)
        year_to        - shu yilgacha (kiradi)
        fuzzy          - True bo'lsa title/author da xato yozuvga ham chidaydi

    Berilmagan (yoki None / bo'sh) shartlar e'tiborga olinmaydi.
    """
    unknown = set(filters) - _ALLOWED_FILTERS
    if unknown:
        raise TypeError(f"Noma'lum shart(lar): {', '.join(sorted(unknown))}")

    fuzzy = bool(filters.get("fuzzy", False))
    title = _clean(filters.get("title"))
    author = _clean(filters.get("author"))
    isbn = _clean_isbn(filters.get("isbn"))
    year = filters.get("year")
    year_from = filters.get("year_from")
    year_to = filters.get("year_to")

    if year is not None:
        year_from = year_to = year

    result = []
    for b in books:
        if title and not _text_match(b.title, title, fuzzy):
            continue
        if author and not _text_match(b.author, author, fuzzy):
            continue
        if isbn and not _isbn_match(b.isbn, isbn):
            continue
        if (year_from is not None or year_to is not None) and not _in_year_range(
            b.year, year_from, year_to
        ):
            continue
        result.append(b)
    return result
