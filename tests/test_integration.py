"""Kutubxona tizimi uchun integratsiya va asosiy modul testlari.
Mas'ul: Ilxom (vazifalar/19_ilxom_core_cli_tests.md)
"""

from datetime import date
import json
import sys
import types
import pytest

from library.core import Library, _create_storage
from library.models import book as book_module
from library.services import (
    book_service,
    history as history_module,
    loan_service,
    member_service,
    stats as stats_module,
)
from library.utils.exceptions import BookNotFoundError, LibraryError, StorageError
import main as cli_main
from tests.conftest import FakeStorage


def _services_ready():
    """Barcha servis va modellar merge qilinganini tekshiradi."""
    return all(
        [
            hasattr(book_service, "BookService"),
            hasattr(member_service, "MemberService"),
            hasattr(loan_service, "LoanService"),
            hasattr(history_module, "History"),
            hasattr(stats_module, "summary"),
            hasattr(book_module.Book, "from_dict"),
        ]
    )


requires_all_modules = pytest.mark.skipif(
    not _services_ready(),
    reason="Boshqa modullar (Book, Member, servislar) hali merge qilinmagan",
)


# --- 1. FakeStorage va conftest testlari ---


def test_fake_storage_load_and_save(fake_storage):
    """FakeStorage ma'lumotni to'g'ri saqlaydi, o'qiydi va nusxalaydi."""
    assert fake_storage.load("books") == []

    items = [{"isbn": "9780132350884", "title": "Clean Code"}]
    fake_storage.save("books", items)

    loaded = fake_storage.load("books")
    assert loaded == items

    # Tashqaridan o'zgartirish ichki xotiraga ta'sir qilmasligi kerak
    loaded[0]["title"] = "O'zgartirilgan"
    assert fake_storage.load("books")[0]["title"] == "Clean Code"


def test_populated_storage_contains_sample_data(populated_storage):
    """populated_storage fixture'ida tayyor kitob va a'zolar bor."""
    assert len(populated_storage.load("books")) >= 2
    assert len(populated_storage.load("members")) >= 2


# --- 2. Library klassi va konfiguratsiya testlari ---


def test_create_storage_invalid_type_raises():
    """Noto'g'ri storage turi berilganda ValueError ko'tariladi."""
    with pytest.raises(ValueError):
        _create_storage("unknown_db")


def test_library_from_config_missing_file_raises(tmp_path):
    """Mavjud bo'lmagan konfiguratsiya fayli StorageError ko'taradi."""
    missing = tmp_path / "nonexistent.json"
    with pytest.raises(StorageError):
        Library.from_config(missing)


def test_library_from_config_selects_storage_and_wires_services(monkeypatch, tmp_path):
    """Library.from_config konfiguratsiya va env asosida storage tanlaydi."""
    created = {}

    class DummySqliteStorage:
        def __init__(self, db_path="data/library.db"):
            created["sqlite_db_path"] = db_path

        def load(self, collection):
            return []

        def save(self, collection, items):
            pass

    class DummyBookService:
        def __init__(self, storage):
            self.storage = storage

        def list_books(self):
            return []

    class DummyMemberService:
        def __init__(self, storage):
            self.storage = storage

        def list_members(self):
            return [{"id": 1}]

    class DummyHistory:
        def __init__(self, storage):
            self.storage = storage

    class DummyLoanService:
        def __init__(self, storage, books, members, history=None, today_func=None):
            self.storage = storage
            self.books = books
            self.members = members
            self.history = history
            self.today_func = today_func

        def active_loans(self):
            return []

        def overdue_loans(self):
            return []

    monkeypatch.setitem(
        sys.modules,
        "library.storage.sqlite_storage",
        types.SimpleNamespace(SqliteStorage=DummySqliteStorage),
    )
    monkeypatch.setattr(book_service, "BookService", DummyBookService, raising=False)
    monkeypatch.setattr(member_service, "MemberService", DummyMemberService, raising=False)
    monkeypatch.setattr(history_module, "History", DummyHistory, raising=False)
    monkeypatch.setattr(loan_service, "LoanService", DummyLoanService, raising=False)
    monkeypatch.setattr(
        stats_module,
        "summary",
        lambda books: {
            "titles": len(books),
            "copies": 0,
            "available": 0,
            "borrowed": 0,
            "top_author": None,
        },
        raising=False,
    )
    monkeypatch.delenv("LIBRARY_STORAGE", raising=False)
    monkeypatch.delenv("LIBRARY_DB_PATH", raising=False)

    cfg_file = tmp_path / "config.json"
    cfg_file.write_text(
        json.dumps({"storage": "sqlite", "db_path": "custom/test.db"}),
        encoding="utf-8",
    )

    lib = Library.from_config(cfg_file)
    assert created["sqlite_db_path"] == "custom/test.db"
    assert lib.loans.books is lib.books
    assert lib.loans.members is lib.members
    assert lib.loans.history is lib.history

    info = lib.summary()
    assert info["titles"] == 0
    assert info["members"] == 1
    assert info["active_loans"] == 0
    assert info["overdue_loans"] == 0


# --- 3. CLI xato boshqaruvi testlari ---


def test_cli_handles_library_error_and_unexpected_error(monkeypatch, capsys):
    """CLI kutilgan LibraryError'da yiqilmaydi, kutilmagan xatoni logga yozadi."""
    choices = iter([1, 2, 0])
    logged_errors = []

    fake_menu = types.SimpleNamespace(choose_menu=lambda title, options: next(choices))
    monkeypatch.setitem(sys.modules, "library.utils.menu", fake_menu)

    def raise_library_error(_lib):
        raise BookNotFoundError("Kitob topilmadi: 9780132350884")

    def raise_unexpected_error(_lib):
        raise RuntimeError("Kutilmagan nosozlik")

    monkeypatch.setitem(cli_main.HANDLERS, 1, raise_library_error)
    monkeypatch.setitem(cli_main.HANDLERS, 2, raise_unexpected_error)
    monkeypatch.setattr(cli_main, "_log_unexpected_error", logged_errors.append)

    cli_main.run(lib=object())

    output = capsys.readouterr().out
    assert "Xatolik:" in output
    assert "Kutilmagan xatolik yuz berdi" in output
    assert len(logged_errors) == 1
    assert isinstance(logged_errors[0], RuntimeError)


# --- 4. To'liq zanjir integratsiya testlari ---


@requires_all_modules
def test_full_borrow_and_return_flow():
    """Kitob qo'shish -> a'zo qo'shish -> berish -> qaytarish to'liq zanjiri."""
    from library.models.book import Book

    storage = FakeStorage()
    current_day = [date(2025, 3, 1)]
    lib = Library(storage=storage, today_func=lambda: current_day[0])

    book = Book("9780132350884", "Clean Code", "Robert Martin", 2008, copies=2)
    lib.books.add_book(book)
    member = lib.members.add_member("Aliyev Vali", "+998901234567", "vali@example.com")

    loan = lib.loans.borrow_book(book.isbn, member.member_id)
    assert lib.books.get_book(book.isbn).available == 1
    assert book.isbn in lib.members.get_member(member.member_id).borrowed_isbns
    assert len(lib.loans.active_loans()) == 1

    # Muddat ichida qaytarish (jarima 0 bo'lishi kerak)
    current_day[0] = date(2025, 3, 10)
    closed_loan, fine_amount = lib.loans.return_book(loan.loan_id)
    assert closed_loan.is_returned() is True
    assert fine_amount == 0
    assert lib.books.get_book(book.isbn).available == 2
    assert lib.members.get_member(member.member_id).borrowed_isbns == []
    assert lib.loans.active_loans() == []

    # Storage'dan qayta yuklanganda holat saqlanib qolishi kerak
    reloaded = Library(storage=storage, today_func=lambda: current_day[0])
    assert reloaded.books.get_book(book.isbn).available == 2
    assert len(reloaded.members.list_members()) == 1
    assert len(reloaded.history.get_all()) >= 2


@requires_all_modules
def test_overdue_return_calculates_fine_with_fake_date():
    """Soxta sana bilan kechiktirib qaytarishda jarima to'g'ri hisoblanadi."""
    from library.models.book import Book

    storage = FakeStorage()
    current_day = [date(2025, 3, 1)]
    lib = Library(storage=storage, today_func=lambda: current_day[0])

    book = Book("9780134685991", "Effective Java", "Joshua Bloch", 2018, copies=1)
    lib.books.add_book(book)
    member = lib.members.add_member("Karimova Malika", "+998912345678", "malika@example.com")

    # 1-martda olingan kitobning muddati 15-mart (14 kun)
    loan = lib.loans.borrow_book(book.isbn, member.member_id)
    assert loan.due_date == date(2025, 3, 15)

    # 20-mart: 5 kun kechikkan -> 2 kun kechirim davri -> 3 * 1000 = 3000 so'm
    current_day[0] = date(2025, 3, 20)
    assert len(lib.loans.overdue_loans()) == 1

    closed_loan, fine_amount = lib.loans.return_book(loan.loan_id)
    assert closed_loan.is_returned() is True
    assert closed_loan.days_overdue() == 5
    assert fine_amount == 3000
    assert lib.books.get_book(book.isbn).available == 1
    assert lib.loans.overdue_loans() == []


@requires_all_modules
def test_library_summary_reflects_live_state():
    """lib.summary() kutubxonaning joriy holatini to'g'ri aks ettiradi."""
    from library.models.book import Book

    storage = FakeStorage()
    lib = Library(storage=storage, today_func=lambda: date(2025, 3, 1))

    lib.books.add_book(Book("9780132350884", "Clean Code", "Robert Martin", 2008, copies=2))
    lib.books.add_book(Book("9780134494166", "Clean Architecture", "Robert Martin", 2017, copies=1))
    member = lib.members.add_member("Aliyev Vali", "+998901234567", "vali@example.com")
    lib.loans.borrow_book("9780132350884", member.member_id)

    info = lib.summary()
    assert info["titles"] == 2
    assert info["copies"] == 3
    assert info["available"] == 2
    assert info["borrowed"] == 1
    assert info["members"] == 1
    assert info["active_loans"] == 1
    assert info["overdue_loans"] == 0


# --- 5. Merge qilingan real modullar bilan integratsiya testlari ---


def test_merged_services_end_to_end_with_json_storage(monkeypatch, tmp_path):
    """Real JsonStorage, BookService, LoanService, Loan, fine, stats, search, sorting va validators zanjiri."""
    from library.services import fine, search, sorting
    from library.storage.json_storage import JsonStorage
    from library.utils.exceptions import BookNotAvailableError, LoanError

    class StubBook:
        def __init__(self, isbn, title, author, year, copies=1, available=None):
            self.isbn = isbn
            self.title = title
            self.author = author
            self.year = year
            self.copies = copies
            self.available = copies if available is None else available

        def borrow(self):
            if self.available <= 0:
                raise BookNotAvailableError(self.isbn)
            self.available -= 1

        def give_back(self):
            self.available += 1

        def to_dict(self):
            return {
                "isbn": self.isbn,
                "title": self.title,
                "author": self.author,
                "year": self.year,
                "copies": self.copies,
                "available": self.available,
            }

        @classmethod
        def from_dict(cls, data):
            return cls(**data)

    class StubMember:
        def __init__(self, member_id, full_name, phone, email, borrowed_isbns=None):
            self.member_id = member_id
            self.full_name = full_name
            self.phone = phone
            self.email = email
            self.borrowed_isbns = list(borrowed_isbns) if borrowed_isbns else []

        def can_borrow(self):
            return len(self.borrowed_isbns) < 3

        def add_book(self, isbn):
            if isbn in self.borrowed_isbns:
                raise LoanError("Bu kitob allaqachon olingan")
            self.borrowed_isbns.append(isbn)

        def remove_book(self, isbn):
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
            return cls(**data)

    class StubMemberService:
        def __init__(self, storage):
            self._storage = storage
            self._members = {
                m["member_id"]: StubMember.from_dict(m)
                for m in storage.load("members")
            }

        def add_member(self, full_name, phone, email):
            next_id = max(self._members, default=0) + 1
            member = StubMember(next_id, full_name, phone, email)
            self._members[next_id] = member
            self.save()
            return member

        def get_member(self, member_id):
            return self._members[member_id]

        def list_members(self):
            return list(self._members.values())

        def save(self):
            self._storage.save("members", [m.to_dict() for m in self._members.values()])

    class StubHistory:
        def __init__(self, storage):
            self._storage = storage
            self._records = list(storage.load("history"))

        def add_record(self, action, isbn, member_id=None):
            self._records.append(
                {"action": action, "isbn": isbn, "member_id": member_id}
            )
            self._storage.save("history", self._records)

        def get_all(self):
            return list(reversed(self._records))

    monkeypatch.setattr(book_service, "Book", StubBook)
    monkeypatch.setattr(member_service, "MemberService", StubMemberService, raising=False)
    monkeypatch.setattr(history_module, "History", StubHistory, raising=False)
    monkeypatch.delenv("LIBRARY_STORAGE", raising=False)
    monkeypatch.delenv("LIBRARY_DATA_DIR", raising=False)

    data_dir = tmp_path / "data"
    cfg_file = tmp_path / "library.json"
    cfg_file.write_text(
        json.dumps({"storage": "json", "folder": str(data_dir)}),
        encoding="utf-8",
    )

    current_day = [date(2025, 3, 1)]
    lib = Library.from_config(cfg_file, today_func=lambda: current_day[0])
    assert isinstance(lib.storage, JsonStorage)

    lib.books.add_book(StubBook("9780132350884", "Clean Code", "Robert Martin", 2008, copies=2))
    lib.books.add_book(StubBook("9780134685991", "Effective Java", "Joshua Bloch", 2018, copies=1))
    member = lib.members.add_member("Aliyev Vali", "+998901234567", "vali@example.com")

    # Real search va sorting tekshiruvi
    found = search.search(lib.books.list_books(), "clean")
    assert len(found) == 1 and found[0].isbn == "9780132350884"
    ordered = sorting.sort_books(lib.books.list_books(), key="year", reverse=True)
    assert [b.year for b in ordered] == [2018, 2008]

    # Real LoanService + real Loan bilan kitob berish
    loan = lib.loans.borrow_book("9780132350884", member.member_id)
    assert loan.due_date == date(2025, 3, 15)
    assert lib.books.get_book("9780132350884").available == 1

    # 20-mart: 5 kun kechikkan -> 2 kun kechirim davri -> 3000 so'm jarima
    current_day[0] = date(2025, 3, 20)
    overdue = lib.loans.overdue_loans()
    assert len(overdue) == 1
    assert fine.total_fines(overdue, today=current_day[0]) == 3000

    # Real stats.summary orqali Library.summary tekshiruvi
    info = lib.summary()
    assert info["titles"] == 2
    assert info["copies"] == 3
    assert info["available"] == 2
    assert info["borrowed"] == 1
    assert info["members"] == 1
    assert info["active_loans"] == 1
    assert info["overdue_loans"] == 1

    # Jarima bilan qaytarish va JSON fayldan qayta yuklash
    closed, fine_amount = lib.loans.return_book(loan.loan_id)
    assert closed.is_returned() is True
    assert fine_amount == 3000
    assert lib.books.get_book("9780132350884").available == 2

    reloaded = Library.from_config(cfg_file, today_func=lambda: current_day[0])
    assert reloaded.books.get_book("9780132350884").available == 2
    assert reloaded.loans.active_loans() == []
    assert len(reloaded.history.get_all()) == 2


def test_cli_overdue_handler_shows_grace_period_and_fines(monkeypatch, capsys):
    """CLI kechikkanlar hisobotida kechirim davri ham, jarimali ijaralar ham to'g'ri chiqadi."""
    from library.models.loan import Loan

    fake_formatters = types.SimpleNamespace(money=lambda amount: f"{amount} so'm")
    monkeypatch.setitem(sys.modules, "library.utils.formatters", fake_formatters)

    # 1 kun kechikkan (kechirim davri -> 0 so'm)
    grace_loan = Loan(1, "9780132350884", 1, date(2025, 3, 1))
    lib_grace = types.SimpleNamespace(
        loans=types.SimpleNamespace(
            overdue_loans=lambda: [grace_loan],
            _today=lambda: date(2025, 3, 16),
        )
    )
    cli_main.handle_overdue_and_fines(lib_grace)
    out_grace = capsys.readouterr().out
    assert "Ijara #1" in out_grace
    assert "kechirim davri" in out_grace

    # 5 kun kechikkan (jarima -> 3000 so'm)
    fined_loan = Loan(2, "9780134685991", 2, date(2025, 3, 1))
    lib_fined = types.SimpleNamespace(
        loans=types.SimpleNamespace(
            overdue_loans=lambda: [fined_loan],
            _today=lambda: date(2025, 3, 20),
        )
    )
    cli_main.handle_overdue_and_fines(lib_fined)
    out_fined = capsys.readouterr().out
    assert "Ijara #2" in out_fined
    assert "3000 so'm" in out_fined
