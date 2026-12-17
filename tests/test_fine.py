"""library/services/fine.py moduli uchun unit testlar."""

import pytest
from library.services.fine import (
    FINE_PER_DAY,
    MAX_FINE,
    calculate_fine,
    fine_for_loan,
    fine_report,
    has_unpaid_fines,
    member_fines,
    total_fines,
)


class FakeLoan:
    """Testlash uchun vaqtinchalik soxta Loan klassi."""

    def __init__(self, loan_id, member_id, days, returned=False):
        self.loan_id = loan_id
        self.member_id = member_id
        self._days = days
        self._returned = returned

    def days_overdue(self, today=None):
        return self._days

    def is_returned(self):
        return self._returned


def test_calculate_fine_grace_period():
    """Kechikmagan va 2 kunlik kechirim davri chegaralarini tekshiradi."""
    assert calculate_fine(0) == 0
    assert calculate_fine(1) == 0
    assert calculate_fine(2) == 0


def test_calculate_fine_after_grace_period():
    """3-kundan boshlab jarima hisoblanishini tekshiradi."""
    assert calculate_fine(3) == 1 * FINE_PER_DAY
    assert calculate_fine(5) == 3 * FINE_PER_DAY


def test_calculate_fine_max_limit():
    """Jarima 50 000 so'mlik maksimum chegaradan oshmasligini tekshiradi."""
    assert calculate_fine(52) == MAX_FINE
    assert calculate_fine(53) == MAX_FINE
    assert calculate_fine(500) == MAX_FINE


def test_calculate_fine_invalid_inputs():
    """Manfiy son va noto'g'ri turlar uchun ValueError chiqishini tekshiradi."""
    with pytest.raises(ValueError):
        calculate_fine(-1)
    with pytest.raises(ValueError):
        calculate_fine("5")
    with pytest.raises(ValueError):
        calculate_fine(3.5)
    with pytest.raises(ValueError):
        calculate_fine(True)
    with pytest.raises(ValueError):
        calculate_fine(None)


def test_fine_for_loan():
    """Loan obyektidan jarima hisoblashni tekshiradi."""
    loan = FakeLoan("L1", "M1", 5)
    assert fine_for_loan(loan) == 3000


def test_total_and_member_fines():
    """Umumiy va a'zo jarimalari (faqat qaytarilmagan ijaralar) yig'indisini tekshiradi."""
    loans = [
        FakeLoan("L1", "M1", 5),                   # 3000 (qaytarilmagan)
        FakeLoan("L2", "M2", 4),                   # 2000 (qaytarilmagan)
        FakeLoan("L3", "M1", 2),                   # 0
        FakeLoan("L4", "M1", 10),                  # 8000 (qaytarilmagan)
        FakeLoan("L5", "M2", 6, returned=True),    # 4000 (qaytarilgan, hisobga kirmaydi)
    ]
    assert total_fines(loans) == 13000
    assert member_fines(loans, "M1") == 11000
    assert member_fines(loans, "M2") == 2000
    assert member_fines(loans, "M99") == 0


def test_has_unpaid_fines():
    """Qaytarilmagan va kechikkan kitob bor-yo'qligini tekshiradi."""
    loans = [
        FakeLoan("L1", "M1", 5, returned=True),
        FakeLoan("L2", "M1", 2, returned=False),
        FakeLoan("L3", "M2", 4, returned=False),
    ]
    assert has_unpaid_fines(loans, "M1") is False
    assert has_unpaid_fines(loans, "M2") is True
    assert has_unpaid_fines(loans, "M3") is False


def test_fine_report_sorting():
    """Hisobot faqat qaytarilmagan va jarimali ijaralarni kamayish tartibida qaytarishini tekshiradi."""
    loans = [
        FakeLoan("L1", "M1", 4),                   # 2000
        FakeLoan("L2", "M2", 2),                   # 0
        FakeLoan("L3", "M3", 100),                 # 50000
        FakeLoan("L4", "M1", 7),                   # 5000
        FakeLoan("L5", "M2", 10, returned=True),   # hisobotga kirmaydi
    ]
    assert fine_report(loans) == [
        ("L3", "M3", 100, 50000),
        ("L4", "M1", 7, 5000),
        ("L1", "M1", 4, 2000),
    ]
