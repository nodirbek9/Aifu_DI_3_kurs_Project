"""Kitoblar bilan ishlash. Mas'ul: Mushtariy (vazifalar/07_mushtariy_book_service.md)"""

from datetime import date

from library.models.book import Book
from library.utils import validators
from library.utils.exceptions import (
    BookNotFoundError,
    DuplicateError,
    LoanError,
    ValidationError,
)


def _check_isbn(isbn):
    """ISBN to'g'riligini validators orqali yoki vaqtinchalik qoida bilan tekshiradi."""
    if hasattr(validators, "is_valid_isbn"):
        return validators.is_valid_isbn(isbn)
    if not isinstance(isbn, str):
        return False
    cleaned = isbn.replace("-", "").strip()
    return cleaned.isdigit() and len(cleaned) in (10, 13)


def _check_non_empty(text):
    """Matn bo'sh emasligini tekshiradi."""
    if hasattr(validators, "is_non_empty"):
        return validators.is_non_empty(text)
    return isinstance(text, str) and bool(text.strip())


def _check_author(author):
    """Muallif ismi to'g'riligini tekshiradi."""
    if hasattr(validators, "is_valid_name"):
        return validators.is_valid_name(author)
    if not isinstance(author, str):
        return False
    stripped = author.strip()
    if not stripped or any(ch.isdigit() for ch in stripped):
        return False
    letters = sum(1 for ch in stripped if ch.isalpha())
    return letters >= 2


def _check_year(year):
    """Nashr yili to'g'ri oraliqda ekanini tekshiradi."""
    if hasattr(validators, "is_valid_year"):
        return validators.is_valid_year(year)
    if not isinstance(year, int) or isinstance(year, bool):
        return False
    return 1000 <= year <= date.today().year


class BookService:
    """Kutubxonadagi barcha kitoblarni boshqaruvchi servis."""

    def __init__(self, storage):
        """Storage'dan kitoblarni yuklaydi va ISBN bo'yicha saqlaydi."""
        self._storage = storage
        self._books = {}
        for item in self._storage.load("books"):
            book = Book.from_dict(item)
            self._books[book.isbn] = book

    def _validate_book(self, book):
        """Kitob maydonlarini tekshiradi, xato bo'lsa ValidationError ko'taradi."""
        if not _check_isbn(book.isbn):
            raise ValidationError("isbn", f"{book.isbn!r} noto'g'ri ISBN")
        if not _check_non_empty(book.title):
            raise ValidationError("title", "kitob nomi bo'sh bo'lmasligi kerak")
        if not _check_author(book.author):
            raise ValidationError("author", f"{book.author!r} noto'g'ri muallif nomi")
        if not _check_year(book.year):
            raise ValidationError("year", f"{book.year!r} noto'g'ri yil")

    def add_book(self, book):
        """Yangi kitob qo'shadi va storage'ga saqlaydi."""
        self._validate_book(book)
        if book.isbn in self._books:
            raise DuplicateError("Kitob", book.isbn)
        self._books[book.isbn] = book
        self.save()

    def get_book(self, isbn):
        """ISBN bo'yicha kitobni qaytaradi, topilmasa BookNotFoundError ko'taradi."""
        if isbn not in self._books:
            raise BookNotFoundError(isbn)
        return self._books[isbn]

    def remove_book(self, isbn):
        """Barcha nusxalari javonda bo'lgan kitobni o'chiradi va saqlaydi."""
        book = self.get_book(isbn)
        if book.available != book.copies:
            raise LoanError(
                f"Kitobning barcha nusxalari qaytarilmagan ({book.available}/{book.copies})"
            )
        del self._books[isbn]
        self.save()

    def list_books(self):
        """Barcha kitoblar ro'yxatini qaytaradi."""
        return list(self._books.values())

    def add_copies(self, isbn, count):
        """Kitobning jami va mavjud nusxalari sonini count ga oshiradi."""
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError("Nusxa soni 1 dan kam bo'lmagan butun son bo'lishi kerak.")
        book = self.get_book(isbn)
        book.copies += count
        book.available += count
        self.save()

    def save(self):
        """Hozirgi kitoblar ro'yxatini storage'ga yozadi."""
        data = [book.to_dict() for book in self._books.values()]
        self._storage.save("books", data)
