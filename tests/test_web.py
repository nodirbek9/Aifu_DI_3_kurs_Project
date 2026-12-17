"""Web sahifalar testi: Flask test_client va xotiradagi soxta Library bilan."""
from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from library.utils.exceptions import LibraryError
from library.web.app import create_app


@dataclass
class FakeBook:
    isbn: str
    title: str
    author: str
    year: int


class FakeBooks:
    def __init__(self):
        self.items = {}

    def add_book(self, book):
        if book.isbn in self.items:
            raise LibraryError("Bu ISBN allaqachon bor")
        self.items[book.isbn] = book

    def remove_book(self, isbn):
        if isbn not in self.items:
            raise LibraryError("Kitob topilmadi")
        del self.items[isbn]

    def list_books(self):
        return list(self.items.values())


class FakeMembers:
    def __init__(self):
        self.items = {}

    def add_member(self, full_name, phone, email):
        member = SimpleNamespace(id=len(self.items) + 1, full_name=full_name,
                                 phone=phone, email=email)
        self.items[member.id] = member
        return member

    def get_member(self, member_id):
        if member_id not in self.items:
            raise LibraryError("A'zo topilmadi")
        return self.items[member_id]

    def list_members(self):
        return list(self.items.values())


class FakeLoans:
    def __init__(self):
        self.items = {}

    def borrow_book(self, isbn, member_id):
        loan = SimpleNamespace(id=len(self.items) + 1, isbn=isbn, member_id=member_id,
                               due_date="2030-01-01", is_overdue=False)
        self.items[loan.id] = loan
        return loan

    def return_book(self, loan_id):
        if loan_id not in self.items:
            raise LibraryError("Ijara topilmadi")
        return self.items.pop(loan_id), 0

    def active_loans(self):
        return list(self.items.values())


@pytest.fixture
def lib():
    return SimpleNamespace(books=FakeBooks(), members=FakeMembers(), loans=FakeLoans())


@pytest.fixture
def client(lib, monkeypatch):
    # Haqiqiy Book ga bog'liq bo'lmaslik uchun soxta Book ishlatamiz
    monkeypatch.setattr("library.web.app.Book", FakeBook)
    app = create_app(lib)
    app.config["TESTING"] = True
    return app.test_client()


BOOK = {"isbn": "111", "title": "Python", "author": "Guido", "year": "2020"}


@pytest.mark.parametrize("url", ["/", "/books", "/books/add", "/members", "/borrow", "/api/books"])
def test_pages_return_200(client, url):
    assert client.get(url).status_code == 200


def test_add_book_then_listed(client, lib):
    response = client.post("/books/add", data=BOOK)
    assert response.status_code == 302
    assert "111" in lib.books.items
    assert b"Python" in client.get("/books").data


def test_add_duplicate_book_shows_error_and_keeps_form(client):
    client.post("/books/add", data=BOOK)
    response = client.post("/books/add", data=BOOK)
    assert response.status_code == 400
    assert "allaqachon".encode() in response.data
    assert b'value="Python"' in response.data


def test_add_book_with_bad_year_does_not_crash(client):
    response = client.post("/books/add", data={**BOOK, "year": "abc"})
    assert response.status_code == 400


def test_search_filters_books(client):
    client.post("/books/add", data=BOOK)
    client.post("/books/add", data={**BOOK, "isbn": "222", "title": "Flask"})
    data = client.get("/books?q=flask").data
    assert b"Flask" in data and b"Python" not in data


def test_delete_requires_post_and_removes(client, lib):
    client.post("/books/add", data=BOOK)
    assert client.get("/books/111/delete").status_code == 405
    assert client.post("/books/111/delete").status_code == 302
    assert lib.books.items == {}


def test_member_borrow_and_return_flow(client, lib):
    client.post("/members", data={"full_name": "Ali", "phone": "1", "email": "a@b.uz"})
    client.post("/books/add", data=BOOK)
    assert client.get("/members/1").status_code == 200

    assert client.post("/borrow", data={"isbn": "111", "member_id": "1"}).status_code == 302
    assert len(lib.loans.items) == 1

    assert client.post("/return/1").status_code == 302
    assert lib.loans.items == {}


def test_unknown_member_redirects_with_message(client):
    response = client.get("/members/99", follow_redirects=True)
    assert response.status_code == 200
    assert "topilmadi".encode() in response.data