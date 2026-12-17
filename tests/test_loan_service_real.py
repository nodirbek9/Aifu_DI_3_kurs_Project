"""LoanService'ni haqiqiy Loan, fine va JsonStorage bilan tekshirish.

Book va Member hali main'da yo'q, shuning uchun ular vaqtincha soxta.
"""
from datetime import date, timedelta
from types import SimpleNamespace

from library.models.loan import Loan
from library.services.loan_service import LoanService
from library.storage.json_storage import JsonStorage
from tests.test_loan_service import FakeBook, FakeMember

START = date(2025, 3, 1)


def make_service(path, today):
    book, member = FakeBook(2), FakeMember()
    books = SimpleNamespace(get_book=lambda isbn: book, save=lambda: None)
    members = SimpleNamespace(get_member=lambda member_id: member, save=lambda: None)
    service = LoanService(JsonStorage(str(path)), books, members, today_func=lambda: today[0])
    return service, book, member


def test_borrow_with_real_loan(tmp_path):
    service, book, member = make_service(tmp_path, [START])

    loan = service.borrow_book("111", 1)

    assert isinstance(loan, Loan)
    assert loan.due_date == date(2025, 3, 15)
    assert book.available == 1
    assert member.borrowed_isbns == ["111"]
    stored = JsonStorage(str(tmp_path)).load("loans")
    assert [Loan.from_dict(d).to_dict() for d in stored] == [loan.to_dict()]


def test_return_with_real_loan_and_fine(tmp_path):
    today = [START]
    service, book, member = make_service(tmp_path, today)
    loan = service.borrow_book("111", 1)

    today[0] = loan.due_date + timedelta(days=5)
    returned, amount = service.return_book(loan.loan_id)

    assert returned.returned_at == today[0]
    assert amount == 3000
    assert book.available == 2
    assert member.borrowed_isbns == []
    stored = JsonStorage(str(tmp_path)).load("loans")
    assert stored[0]["returned_at"] == today[0].isoformat()
