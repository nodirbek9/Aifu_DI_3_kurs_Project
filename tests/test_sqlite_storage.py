"""SqliteStorage uchun pytest testlari."""

import json
import sqlite3
import threading
from pathlib import Path

import pytest

from library.storage.sqlite_storage import SqliteStorage
from library.utils.exceptions import StorageError


def test_save_and_load_preserves_types(tmp_path: Path) -> None:
    """Saqlash va yuklash barcha ma'lumot turlarini aslicha qaytarishi kerak."""
    db_file = tmp_path / "test_library.db"
    books = [
        {
            "isbn": "978-0134685991",
            "title": "Effective Java",
            "author": "Joshua Bloch",
            "year": 2018,
            "copies": 5,
            "available": 3,
            "rating": 4.9,
            "active": True,
        },
        {
            "isbn": "978-1492056355",
            "title": "Fluent Python",
            "author": "Luciano Ramalho",
            "year": 2022,
            "copies": 2,
            "available": 2,
            "rating": 5.0,
            "active": False,
        },
    ]

    with SqliteStorage(db_file) as storage:
        storage.save("books", books)
        loaded = storage.load("books")

    assert loaded == books
    assert isinstance(loaded[0]["year"], int)
    assert isinstance(loaded[0]["title"], str)
    assert isinstance(loaded[0]["rating"], float)
    assert isinstance(loaded[0]["active"], bool)


def test_save_replaces_old_data(tmp_path: Path) -> None:
    """Qayta save chaqirilganda eski yozuvlar almashtirilishi kerak."""
    db_file = tmp_path / "overwrite.db"
    with SqliteStorage(db_file) as storage:
        storage.save("books", [{"id": 1}, {"id": 2}])
        storage.save("books", [{"id": 3}])
        assert storage.load("books") == [{"id": 3}]


def test_load_empty_collection_returns_empty_list(tmp_path: Path) -> None:
    """Mavjud bo'lmagan yoki bo'sh kolleksiya [] qaytarishi kerak."""
    db_file = tmp_path / "empty.db"
    with SqliteStorage(db_file) as storage:
        assert storage.load("books") == []


@pytest.mark.parametrize(
    "bad_name",
    [
        "",
        "books; DROP TABLE records;--",
        "books-list",
        "books users",
        "../books",
    ],
)
def test_invalid_collection_name_raises_value_error(
    tmp_path: Path, bad_name: str
) -> None:
    """Noto'g'ri kolleksiya nomi ValueError chiqarishi kerak."""
    db_file = tmp_path / "invalid.db"
    with SqliteStorage(db_file) as storage:
        with pytest.raises(ValueError):
            storage.load(bad_name)
        with pytest.raises(ValueError):
            storage.save(bad_name, [{"id": 1}])


def test_sqlite_error_wrapped_in_storage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """sqlite3.Error xatosi StorageError ichiga o'ralishi kerak."""
    db_file = tmp_path / "error.db"
    storage = SqliteStorage(db_file)

    class BrokenConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            return False

        def execute(self, *args, **kwargs):
            raise sqlite3.OperationalError("sinov xatoligi")

    monkeypatch.setattr(storage, "_conn", BrokenConnection())

    with pytest.raises(StorageError):
        storage.load("books")


def test_invalid_json_wrapped_in_storage_error(tmp_path: Path) -> None:
    """Buzilgan JSON (JSONDecodeError) StorageError ichiga o'ralishi kerak."""
    db_file = tmp_path / "bad_json.db"
    with SqliteStorage(db_file) as storage:
        with storage._conn:
            storage._conn.execute(
                "INSERT INTO records (collection, position, data) VALUES (?, ?, ?)",
                ("books", 0, "{noto'g'ri json"),
            )
        with pytest.raises(StorageError):
            storage.load("books")


def test_thread_safety(tmp_path: Path) -> None:
    """SqliteStorage boshqa threaddan xatosiz ishlashi kerak."""
    db_file = tmp_path / "threads.db"
    storage = SqliteStorage(db_file)
    storage.save("books", [{"title": "Clean Code"}])

    results = []
    errors = []

    def worker() -> None:
        try:
            results.append(storage.load("books"))
        except Exception as exc:
            errors.append(exc)

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join()
    storage.close()

    assert not errors
    assert results == [[{"title": "Clean Code"}]]


def test_json_and_sqlite_return_same_result(tmp_path: Path) -> None:
    """SQLite va JSON saqlash bir xil natija qaytarishi kerak."""
    items = [
        {"isbn": "111", "title": "Clean Code", "year": 2008, "available": 1},
        {"isbn": "222", "title": "Refactoring", "year": 2018, "available": 0},
    ]

    try:
        from library.storage.json_storage import JsonStorage  # type: ignore

        json_storage = JsonStorage(tmp_path / "json_data")
        json_storage.save("books", items)
        json_loaded = json_storage.load("books")
    except ImportError:
        json_file = tmp_path / "books.json"
        json_file.write_text(json.dumps(items), encoding="utf-8")
        json_loaded = json.loads(json_file.read_text(encoding="utf-8"))

    with SqliteStorage(tmp_path / "library.db") as sqlite_storage:
        sqlite_storage.save("books", items)
        sqlite_loaded = sqlite_storage.load("books")

    assert sqlite_loaded == json_loaded == items
