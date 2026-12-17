"""A'zo (kitobxon) modeli. Mas'ul: Buroxila (vazifalar/02_buroxila_member.md)"""



from library.utils.exceptions import LoanError

MAX_BOOKS = 3  # bir a'zo bir vaqtda ko'pi bilan nechta kitob olishi mumkin


class Member:
    def __init__(self, member_id, full_name, phone, email, borrowed_isbns=None):
        if not isinstance(full_name, str) or not full_name.strip():
            raise ValueError("Ism va familiya bo'sh bo'lmasligi kerak")

        self.member_id = int(member_id)
        self.full_name = full_name.strip()
        self.phone = phone
        self.email = email
        self.borrowed_isbns = list(borrowed_isbns) if borrowed_isbns is not None else []

    def can_borrow(self):
        return len(self.borrowed_isbns) < MAX_BOOKS

    def add_book(self, isbn):
        if not self.can_borrow():
            raise LoanError(f"A'zo {MAX_BOOKS} tadan ko'p kitob ololmaydi")
        if isbn in self.borrowed_isbns:
            raise LoanError(f"Bu kitob ({isbn}) allaqachon olingan")
        self.borrowed_isbns.append(isbn)

    def remove_book(self, isbn):
        if isbn not in self.borrowed_isbns:
            raise LoanError(f"Bu kitob ({isbn}) a'zoda yo'q")
        self.borrowed_isbns.remove(isbn)

    def to_dict(self):
        return {
            "member_id": self.member_id,
            "full_name": self.full_name,
            "phone": self.phone,
            "email": self.email,
            "borrowed_isbns": list(self.borrowed_isbns),
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            member_id=data["member_id"],
            full_name=data["full_name"],
            phone=data["phone"],
            email=data["email"],
            borrowed_isbns=data.get("borrowed_isbns", []),
        )

    def __str__(self):
        return f"#{self.member_id} {self.full_name} ({self.phone})"
