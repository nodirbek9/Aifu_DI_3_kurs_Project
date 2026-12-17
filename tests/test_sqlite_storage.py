import json
import sqlite3
from pathlib import Path

import pytest

from library.storage.sqlite_storage import SqliteStorage
from library.utils.exceptions import StorageError


def test_save_and_load_preserves_types(tmp_path: Path) -> None:
    """Save and load should return the exact same dicts and data types."""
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
    """Calling save again should overwrite previous records in the collection."""
    db_file = tmp_path / "overwrite.db"
    with SqliteStorage(db_file) as storage:
        storage.save("books", [{"id": 1}, {"id": 2}])
        storage.save("books", [{"id": 3}])
        assert storage.load("books") == [{"id": 3}]


def test_load_empty_collection_returns_empty_list(tmp_path: Path) -> None:
    """Loading a missing or empty collection should return []."""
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
    """Invalid collection names must raise ValueError."""
    db_file = tmp_path / "invalid.db"
    with SqliteStorage(db_file) as storage:
        with pytest.raises(ValueError):
            storage.load(bad_name)
        with pytest.raises(ValueError):
            storage.save(bad_name, [{"id": 1}])


def test_sqlite_error_wrapped_in_storage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """sqlite3.Error should be wrapped and raised as StorageError."""
    db_file = tmp_path / "error.db"
    storage = SqliteStorage(db_file)

    def broken_execute(*args, **kwargs):
        raise sqlite3.OperationalError("simulated error")

    monkeypatch.setattr(storage._conn, "execute", broken_execute)

    with pytest.raises(StorageError):
        storage.load("books")

    storage.close()


def test_json_and_sqlite_return_same_result(tmp_path: Path) -> None:
    """SQLite storage should return the same data as JSON storage."""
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
