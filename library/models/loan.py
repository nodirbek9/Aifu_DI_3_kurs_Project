"""Ijara (qarz) modeli. Mas'ul: Nigora (vazifalar/14_nigora_loan.md)"""

from datetime import date, datetime, timedelta

from library.utils.exceptions import LoanError

LOAN_DAYS = 14  # kitob necha kunga beriladi


def _ensure_date(value, field_name):
    """Qiymat datetime emas, aynan datetime.date ekanini tekshiradi."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValueError(f"{field_name} datetime.date obyekt bo'lishi kerak.")
    return value


class Loan:
    """Kutubxonadan olingan kitob ijarasini ifodalovchi klass."""

    def __init__(
        self,
        loan_id,
        isbn,
        member_id,
        borrowed_at,
        due_date=None,
        returned_at=None,
    ):
        """Ijara yozuvini yaratadi va sanalarni tekshiradi."""
        borrowed = _ensure_date(borrowed_at, "borrowed_at")
        if due_date is None:
            due = borrowed + timedelta(days=LOAN_DAYS)
        else:
            due = _ensure_date(due_date, "due_date")
            if due < borrowed:
                raise ValueError("due_date borrowed_at dan oldin bo'lishi mumkin emas.")

        returned = None
        if returned_at is not None:
            returned = _ensure_date(returned_at, "returned_at")
            if returned < borrowed:
                raise ValueError("returned_at borrowed_at dan oldin bo'lishi mumkin emas.")

        self.loan_id = loan_id
        self.isbn = isbn
        self.member_id = member_id
        self.borrowed_at = borrowed
        self.due_date = due
        self.returned_at = returned

    def is_returned(self):
        """Kitob qaytarilgan bo'lsa True qaytaradi."""
        return self.returned_at is not None

    def is_overdue(self, today=None):
        """Kitob qaytarilmagan va muddati o'tgan bo'lsa True qaytaradi."""
        if self.is_returned():
            return False
        current = date.today() if today is None else _ensure_date(today, "today")
        return current > self.due_date

    def days_overdue(self, today=None):
        """Ijara necha kun kechikkanini qaytaradi (kechikmagan bo'lsa 0)."""
        if self.is_returned():
            delta = (self.returned_at - self.due_date).days
        else:
            current = date.today() if today is None else _ensure_date(today, "today")
            delta = (current - self.due_date).days
        return max(0, delta)

    def days_left(self, today=None):
        """Qaytarish muddatigacha qolgan kunlar sonini qaytaradi (kechikkan bo'lsa 0)."""
        if self.is_returned():
            return 0
        current = date.today() if today is None else _ensure_date(today, "today")
        return max(0, (self.due_date - current).days)

    def close(self, on=None):
        """Kitob qaytarilganini belgilaydi."""
        if self.is_returned():
            raise LoanError(f"Ijara #{self.loan_id} allaqachon yopilgan.")
        return_date = date.today() if on is None else _ensure_date(on, "on")
        if return_date < self.borrowed_at:
            raise ValueError("Qaytarish sanasi olingan sanadan oldin bo'lishi mumkin emas.")
        self.returned_at = return_date

    def to_dict(self):
        """Ijara ma'lumotlarini JSON'ga mos dict ko'rinishida qaytaradi."""
        return {
            "loan_id": self.loan_id,
            "isbn": self.isbn,
            "member_id": self.member_id,
            "borrowed_at": self.borrowed_at.isoformat(),
            "due_date": self.due_date.isoformat(),
            "returned_at": self.returned_at.isoformat() if self.returned_at else None,
        }

    @classmethod
    def from_dict(cls, data):
        """Dict'dan Loan obyektini tiklaydi."""
        returned_raw = data.get("returned_at")
        return cls(
            loan_id=data["loan_id"],
            isbn=data["isbn"],
            member_id=data["member_id"],
            borrowed_at=date.fromisoformat(data["borrowed_at"]),
            due_date=date.fromisoformat(data["due_date"]) if data.get("due_date") else None,
            returned_at=date.fromisoformat(returned_raw) if returned_raw else None,
        )

    def __str__(self):
        """Ijara haqida o'qishga qulay matn qaytaradi."""
        due_text = self.due_date.strftime("%d.%m.%Y")
        return f"Ijara #{self.loan_id}: kitob {self.isbn}, a'zo #{self.member_id}, muddat {due_text}"
