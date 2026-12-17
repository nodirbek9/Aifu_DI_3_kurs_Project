"""Loyihadagi xatolar. Mas'ul: Umidjon (vazifalar/08_umidjon_exceptions.md)

Hozircha faqat nomlari bor, boshqalar import qila olishi uchun.
Umidjon ularni to'liqroq qiladi, nomlarni O'ZGARTIRMASLIK kerak.
"""


class LibraryError(Exception):
    pass


class ValidationError(LibraryError):
    pass


class DuplicateError(LibraryError):
    pass


class BookNotFoundError(LibraryError):
    pass


class MemberNotFoundError(LibraryError):
    pass


class BookNotAvailableError(LibraryError):
    pass


class LoanError(LibraryError):
    pass


class StorageError(LibraryError):
    pass
