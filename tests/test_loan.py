"""Loan klassi uchun pytest testlari. Mas'ul: Nigora (vazifalar/14_nigora_loan.md)"""

from datetime import date, datetime
import pytest

from library.models.loan import LOAN_DAYS, Loan
from library.utils.exceptions import LoanError


def test_loan_creation_default_due_date_and_str():
    """Standart holatda due_date 14 kun keyinga qo'yiladi va __str__ to'g'ri chiqadi."""
    loan = Loan(7, "9780132350884", 3, date(2025, 3, 5))

    assert LOAN_DAYS == 14
    assert loan.due_date == date(2025, 3, 19)
    assert loan.is_returned() is False
    assert loan.is_overdue(date(2025, 3, 19)) is False
    assert loan.days_left(date(2025, 3, 10)) == 9
    assert str(loan) == "Ijara #7: kitob 9780132350884, a'zo #3, muddat 19.03.2025"


def test_loan_overdue_and_days_overdue():
    """Muddati o'tgan ijarada kechikish va kunlar soni to'g'ri hisoblanadi."""
    loan = Loan(1, "111", 5, date(2025, 3, 1))

    assert loan.is_overdue(date(2025, 3, 20)) is True
    assert loan.days_overdue(date(2025, 3, 20)) == 5
    assert loan.days_left(date(2025, 3, 20)) == 0

    loan.close(date(2025, 3, 18))
    assert loan.is_returned() is True
    assert loan.is_overdue(date(2025, 3, 25)) is False
    assert loan.days_overdue() == 3


def test_loan_double_close_raises_loan_error():
    """Allaqachon qaytarilgan ijarani ikkinchi marta yopish LoanError ko'taradi."""
    loan = Loan(2, "222", 1, date(2025, 3, 1))
    loan.close(date(2025, 3, 5))

    with pytest.raises(LoanError):
        loan.close(date(2025, 3, 6))


def test_loan_invalid_dates_raise_value_error():
    """Noto'g'ri sanalar (oldinroq sana yoki datetime) ValueError ko'taradi."""
    with pytest.raises(ValueError):
        Loan(1, "111", 1, date(2025, 3, 10), due_date=date(2025, 3, 5))

    with pytest.raises(ValueError):
        Loan(1, "111", 1, datetime(2025, 3, 10, 12, 0))

    loan = Loan(1, "111", 1, date(2025, 3, 10))
    with pytest.raises(ValueError):
        loan.close(date(2025, 3, 9))


def test_loan_to_dict_and_from_dict_roundtrip():
    """to_dict va from_dict ochiq hamda yopiq ijarani to'liq tiklaydi."""
    active = Loan(3, "9780132350884", 2, date(2025, 3, 1))
    data = active.to_dict()
    assert data == {
        "loan_id": 3,
        "isbn": "9780132350884",
        "member_id": 2,
        "borrowed_at": "2025-03-01",
        "due_date": "2025-03-15",
        "returned_at": None,
    }
    restored = Loan.from_dict(data)
    assert restored.loan_id == 3
    assert restored.borrowed_at == date(2025, 3, 1)
    assert restored.due_date == date(2025, 3, 15)
    assert restored.returned_at is None

    active.close(date(2025, 3, 12))
    restored_closed = Loan.from_dict(active.to_dict())
    assert restored_closed.returned_at == date(2025, 3, 12)
    assert restored_closed.is_returned() is True
