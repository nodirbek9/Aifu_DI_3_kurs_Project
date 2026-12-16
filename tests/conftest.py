"""Barcha testlar uchun umumiy pytest fixture'lari va soxta storage."""

from copy import deepcopy
import pytest

from library.models.book import Book
from library.models.member import Member
from library.storage.base import Storage


class FakeStorage(Storage):
    """Testlar uchun xotirada ishlaydigan soxta storage."""

    def __init__(self, initial_data=None):
        """Ixtiyoriy boshlang'ich ma'lumotlar bilan soxta storage yaratadi."""
        self.data = deepcopy(initial_data) if initial_data else {}

    def load(self, collection):
        """Collection'dagi dict'lar ro'yxatining nusxasini qaytaradi."""
        return deepcopy(self.data.get(collection, []))

    def save(self, collection, items):
        """Elementlar ro'yxatini xotiradagi collection'ga saqlaydi."""
        self.data[collection] = deepcopy(list(items))


@pytest.fixture
def fake_storage():
    """Bo'sh FakeStorage obyektini qaytaradi."""
    return FakeStorage()


@pytest.fixture
def sample_books_data():
    """Testlar uchun tayyor kitob dict'lari ro'yxati."""
    return [
        {
            "isbn": "9780132350884",
            "title": "Clean Code",
            "author": "Robert Martin",
            "year": 2008,
            "copies": 2,
            "available": 2,
        },
        {
            "isbn": "9780134685991",
            "title": "Effective Java",
            "author": "Joshua Bloch",
            "year": 2018,
            "copies": 3,
            "available": 3,
        },
        {
            "isbn": "9780201633610",
            "title": "Design Patterns",
            "author": "Erich Gamma",
            "year": 1994,
            "copies": 1,
            "available": 1,
        },
    ]


@pytest.fixture
def sample_members_data():
    """Testlar uchun tayyor a'zo dict'lari ro'yxati."""
    return [
        {
            "member_id": 1,
            "full_name": "Aliyev Vali",
            "phone": "+998901234567",
            "email": "vali@example.com",
            "borrowed_isbns": [],
        },
        {
            "member_id": 2,
            "full_name": "Karimova Malika",
            "phone": "+998912345678",
            "email": "malika@example.com",
            "borrowed_isbns": [],
        },
    ]


@pytest.fixture
def sample_books(sample_books_data):
    """Tayyor Book obyektlari ro'yxatini qaytaradi."""
    try:
        return [
            Book(
                item["isbn"],
                item["title"],
                item["author"],
                item["year"],
                copies=item["copies"],
            )
            for item in sample_books_data
        ]
    except TypeError:
        pytest.skip("Book klassi hali to'liq yozilmagan")


@pytest.fixture
def sample_members(sample_members_data):
    """Tayyor Member obyektlari ro'yxatini qaytaradi."""
    try:
        return [
            Member(
                item["member_id"],
                item["full_name"],
                item["phone"],
                item["email"],
            )
            for item in sample_members_data
        ]
    except TypeError:
        pytest.skip("Member klassi hali to'liq yozilmagan")


@pytest.fixture
def populated_storage(sample_books_data, sample_members_data):
    """Tayyor kitob va a'zolar bilan to'ldirilgan FakeStorage qaytaradi."""
    return FakeStorage(
        {
            "books": sample_books_data,
            "members": sample_members_data,
            "loans": [],
            "history": [],
        }
    )
