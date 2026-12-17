"""Kitob berish va qaytarib olish. Mas'ul: Shamshod (vazifalar/16_shamshod_loan_service.md)"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import date

from library.models.loan import Loan
from library.models.member import MAX_BOOKS
from library.services import fine
from library.utils.exceptions import BookNotAvailableError, LoanError


class LoanService:
    """Kitob, a'zo, ijara, jarima va tarix qismlarini bog'laydigan servis."""

    def __init__(self, storage, book_service, member_service, history=None, today_func=None):
        """Saqlangan ijaralarni yuklaydi va bog'liq servislarni eslab qoladi."""
        self._storage = storage
        self._books = book_service
        self._members = member_service
        self._history = history
        self._today = today_func or date.today
        self._loans = [Loan.from_dict(d) for d in storage.load("loans")]

    def save(self):
        """Ijaralarni storage'ga yozadi."""
        self._storage.save("loans", [loan.to_dict() for loan in self._loans])

    @contextmanager
    def _transaction(self, *objects):
        """Blok ichida xato chiqsa obyektlar va ijaralar ro'yxatini avvalgi holiga qaytaradi."""
        snapshots = [(obj, deepcopy(vars(obj))) for obj in objects]
        loans = list(self._loans)
        saved = []  # diskka yozishga uringan qadamlar

        def persist():
            for step in (self._books.save, self._members.save, self.save):
                saved.append(step)
                step()

        try:
            yield persist
        except Exception:
            for obj, state in snapshots:
                vars(obj).clear()
                vars(obj).update(state)
            self._loans[:] = loans
            # Yozib bo'lingan collection'larni eski holat bilan qayta yozamiz
            for step in saved:
                try:
                    step()
                except Exception:
                    pass  # asl xato yo'qolib ketmasin
            raise

    def borrow_book(self, isbn, member_id):
        """Tekshiruvlardan o'tsa kitobni a'zoga beradi va yangi Loan'ni qaytaradi."""
        member = self._members.get_member(member_id)
        book = self._books.get_book(isbn)
        today = self._today()

        if not member.can_borrow():
            raise LoanError(f"A'zo bir vaqtda {MAX_BOOKS} tadan ortiq kitob ola olmaydi")
        if fine.has_unpaid_fines(self._loans, member_id, today):
            raise LoanError("A'zoda muddati o'tgan, qaytarilmagan kitob bor")
        if book.available <= 0:
            raise BookNotAvailableError(isbn)

        with self._transaction(book, member) as persist:
            book.borrow()
            member.add_book(isbn)
            next_id = max((x.loan_id for x in self._loans), default=0) + 1
            loan = Loan(next_id, isbn, member_id, today)
            self._loans.append(loan)
            persist()
            if self._history is not None:
                self._history.add_record("borrow", isbn, member_id)
        return loan

    def return_book(self, loan_id):
        """Kitobni qabul qiladi va (loan, jarima summasi) kortejini qaytaradi."""
        loan = self.get_loan(loan_id)
        if loan.is_returned():
            raise LoanError(f"Ijara #{loan_id} allaqachon qaytarilgan")
        book = self._books.get_book(loan.isbn)
        member = self._members.get_member(loan.member_id)
        today = self._today()

        with self._transaction(loan, book, member) as persist:
            loan.close(today)
            book.give_back()
            member.remove_book(loan.isbn)
            amount = fine.fine_for_loan(loan, today)
            persist()
            if self._history is not None:
                self._history.add_record("return", loan.isbn, loan.member_id)
        return loan, amount

    def get_loan(self, loan_id):
        """ID bo'yicha ijarani qaytaradi, topilmasa LoanError."""
        for loan in self._loans:
            if loan.loan_id == loan_id:
                return loan
        raise LoanError(f"Ijara topilmadi: {loan_id}")

    def active_loans(self):
        """Qaytarilmagan ijaralar."""
        return [loan for loan in self._loans if not loan.is_returned()]

    def member_loans(self, member_id, only_active=True):
        """Bitta a'zoning ijaralari (standart holda faqat faollari)."""
        return [
            loan for loan in self._loans
            if loan.member_id == member_id and not (only_active and loan.is_returned())
        ]

    def overdue_loans(self):
        """Muddati o'tgan, qaytarilmagan ijaralar."""
        today = self._today()
        return [loan for loan in self._loans if loan.is_overdue(today)]
