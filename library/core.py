"""Hamma servislarni bir joyga yig'adigan Library klassi.
Mas'ul: Ilxom (vazifalar/19_ilxom_core_cli_tests.md)

Web va CLI ikkalasi ham shu klassdan foydalanadi, shuning uchun ichki tuzilishi
quyidagicha bo'lishi SHART:

    lib = Library(storage=None)   # storage berilmasa JsonStorage("data")
    lib.books      -> BookService
    lib.members    -> MemberService
    lib.loans      -> LoanService
    lib.history    -> History
"""

import json
import os
from pathlib import Path

from library.utils.exceptions import StorageError


def _create_storage(storage_type="json", folder="data", db_path="data/library.db"):
    """Berilgan turga mos storage obyektini yaratadi."""
    kind = (storage_type or "json").strip().lower()
    if kind == "json":
        from library.storage.json_storage import JsonStorage

        return JsonStorage(folder)
    if kind == "sqlite":
        from library.storage.sqlite_storage import SqliteStorage

        return SqliteStorage(db_path)
    raise ValueError(
        f"Noto'g'ri storage turi: {storage_type!r}. 'json' yoki 'sqlite' bo'lishi kerak."
    )


def _create_storage_from_env():
    """Muhit o'zgaruvchilari asosida standart storage yaratadi."""
    storage_type = os.environ.get("LIBRARY_STORAGE", "json")
    folder = os.environ.get("LIBRARY_DATA_DIR", "data")
    db_path = os.environ.get("LIBRARY_DB_PATH", "data/library.db")
    return _create_storage(storage_type=storage_type, folder=folder, db_path=db_path)


class Library:
    """Kutubxonaning barcha servislarini birlashtiruvchi asosiy klass."""

    def __init__(self, storage=None, today_func=None):
        """Storage va barcha servislarni to'g'ri bog'liqlik tartibida ishga tushiradi."""
        from library.services.book_service import BookService
        from library.services.history import History
        from library.services.loan_service import LoanService
        from library.services.member_service import MemberService

        self.storage = storage if storage is not None else _create_storage_from_env()
        self.books = BookService(self.storage)
        self.members = MemberService(self.storage)
        self.history = History(self.storage)
        self.loans = LoanService(
            self.storage,
            self.books,
            self.members,
            history=self.history,
            today_func=today_func,
        )

    @classmethod
    def from_config(cls, path=None, today_func=None):
        """Konfiguratsiya fayli (JSON) yoki muhit o'zgaruvchisidan Library yaratadi.

        JSON konfiguratsiya namunasi:
            {"storage": "sqlite", "db_path": "data/library.db"}
            {"storage": "json", "folder": "data"}
        """
        config = {}
        if path is not None:
            config_path = Path(path)
            if not config_path.exists():
                raise StorageError(f"Konfiguratsiya fayli topilmadi: {config_path}")
            try:
                config = json.loads(config_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise StorageError(
                    f"Konfiguratsiya faylini o'qib bo'lmadi ({config_path}): {exc}"
                ) from exc
            if not isinstance(config, dict):
                raise ValueError("Konfiguratsiya fayli JSON obyekt (dict) bo'lishi kerak.")

        storage_type = os.environ.get("LIBRARY_STORAGE") or config.get("storage", "json")
        folder = os.environ.get("LIBRARY_DATA_DIR") or config.get("folder", "data")
        db_path = os.environ.get("LIBRARY_DB_PATH") or config.get(
            "db_path", "data/library.db"
        )
        storage = _create_storage(
            storage_type=storage_type,
            folder=folder,
            db_path=db_path,
        )
        return cls(storage=storage, today_func=today_func)

    def summary(self):
        """Kutubxona haqida qisqa statistika lug'atini qaytaradi."""
        from library.services import stats

        book_list = self.books.list_books()
        report = dict(stats.summary(book_list))
        report["members"] = len(self.members.list_members())
        report["active_loans"] = len(self.loans.active_loans())
        report["overdue_loans"] = len(self.loans.overdue_loans())
        return report
