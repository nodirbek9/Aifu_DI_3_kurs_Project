"""LoanService testlari. Boshqa modullar hali tayyor emas, shuning uchun soxta obyektlar ishlatiladi."""
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from library.services import loan_service as ls
from library.utils.exceptions import BookNotAvailableError, LoanError

TODAY = date(2025, 3, 1)


class FakeLoan:
    def __init__(self, loan_id, isbn, member_id, borrowed_at, due_date=None, returned_at=None):
        self.loan_id, self.isbn, self.member_id = loan_id, isbn, member_id
        self.borrowed_at = borrowed_at
        self.due_date = due_date or borrowed_at + timedelta(days=14)
        self.returned_at = returned_at

    def is_returned(self):
        return self.returned_at is not None

    def is_overdue(self, today):
        return not self.is_returned() and today > self.due_date

    def days_overdue(self, today):
        return max(((self.returned_at or today) - self.due_date).days, 0)

    def close(self, on):
        self.returned_at = on

    def to_dict(self):
        return dict(vars(self))

    @classmethod
    def from_dict(cls, data):
        return cls(**data)


class FakeBook:
    def __init__(self, copies):
        self.copies = self.available = copies

    def borrow(self):
        self.available -= 1

    def give_back(self):
        self.available += 1


class FakeMember:
    def __init__(self):
        self.borrowed_isbns = []

    def can_borrow(self):
        return len(self.borrowed_isbns) < 3

    def add_book(self, isbn):
        if isbn in self.borrowed_isbns:
            raise LoanError("takror")
        self.borrowed_isbns.append(isbn)

    def remove_book(self, isbn):
        if isbn not in self.borrowed_isbns:
            raise LoanError("yo'q")
        self.borrowed_isbns.remove(isbn)


class FakeStorage:
    def __init__(self):
        self.data = {}

    def load(self, name):
        return self.data.get(name, [])

    def save(self, name, items):
        self.data[name] = items


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setattr(ls, "Loan", FakeLoan)
    monkeypatch.setattr(ls.fine, "has_unpaid_fines", lambda loans, mid, today: any(
        x.member_id == mid and x.is_overdue(today) for x in loans), raising=False)
    monkeypatch.setattr(ls.fine, "fine_for_loan", lambda loan, today: max(
        loan.days_overdue(today) - 2, 0) * 1000, raising=False)

    e = SimpleNamespace(today=TODAY, book=FakeBook(2), member=FakeMember(),
                        storage=FakeStorage(), records=[])
    e.books = SimpleNamespace(get_book=lambda isbn: e.book, save=lambda: None)
    e.members = SimpleNamespace(get_member=lambda mid: e.member, save=lambda: None)
    history = SimpleNamespace(add_record=lambda *args: e.records.append(args))
    e.service = ls.LoanService(e.storage, e.books, e.members, history, lambda: e.today)
    return e


def test_borrow_success(env):
    loan = env.service.borrow_book("111", 1)
    assert loan.loan_id == 1
    assert env.book.available == 1
    assert env.member.borrowed_isbns == ["111"]
    assert len(env.storage.data["loans"]) == 1
    assert env.records == [("borrow", "111", 1)]


def test_borrow_limit(env):
    env.member.borrowed_isbns = ["a", "b", "c"]
    with pytest.raises(LoanError, match="3 tadan ortiq kitob ola olmaydi"):
        env.service.borrow_book("111", 1)
    assert env.book.available == 2


def test_book_not_available(env):
    env.book.available = 0
    with pytest.raises(BookNotAvailableError):
        env.service.borrow_book("111", 1)
    assert env.member.borrowed_isbns == []


def test_member_with_overdue_book(env):
    env.service.borrow_book("111", 1)
    env.today += timedelta(days=15)
    with pytest.raises(LoanError):
        env.service.borrow_book("222", 1)
    assert env.book.available == 1


def test_return_book(env):
    loan = env.service.borrow_book("111", 1)
    returned, amount = env.service.return_book(loan.loan_id)
    assert returned.is_returned() and amount == 0
    assert env.book.available == 2
    assert env.member.borrowed_isbns == []
    assert env.records[-1] == ("return", "111", 1)


def test_return_with_fine(env):
    loan = env.service.borrow_book("111", 1)
    env.today += timedelta(days=19)
    assert env.service.return_book(loan.loan_id)[1] == 3000


def test_return_twice(env):
    loan = env.service.borrow_book("111", 1)
    env.service.return_book(loan.loan_id)
    with pytest.raises(LoanError):
        env.service.return_book(loan.loan_id)


def test_loan_not_found(env):
    with pytest.raises(LoanError):
        env.service.get_loan(999)


def test_queries(env):
    first = env.service.borrow_book("111", 1)
    second = env.service.borrow_book("222", 1)
    env.service.return_book(first.loan_id)
    assert env.service.active_loans() == [second]
    assert env.service.member_loans(1) == [second]
    assert env.service.member_loans(1, only_active=False) == [first, second]
    env.today += timedelta(days=15)
    assert env.service.overdue_loans() == [second]


def test_rollback_when_add_book_fails(env):
    env.member.borrowed_isbns = ["111"]
    with pytest.raises(LoanError):
        env.service.borrow_book("111", 1)
    assert env.book.available == 2
    assert env.service.active_loans() == []


def test_rollback_when_save_fails(env):
    real_save = env.storage.save
    calls = []

    def flaky(name, items):
        calls.append(name)
        if len(calls) == 1:
            raise OSError("disk")
        real_save(name, items)

    env.storage.save = flaky
    with pytest.raises(OSError):
        env.service.borrow_book("111", 1)
    assert env.book.available == 2
    assert env.member.borrowed_isbns == []
    assert env.storage.data["loans"] == []


def test_rollback_when_return_fails(env):
    loan = env.service.borrow_book("111", 1)
    env.member.borrowed_isbns = []
    with pytest.raises(LoanError):
        env.service.return_book(loan.loan_id)
    assert not loan.is_returned()
    assert env.book.available == 1
