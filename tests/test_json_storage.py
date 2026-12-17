import pytest

from library.storage.json_storage import JsonStorage
from library.utils.exceptions import StorageError


def test_save_and_load(tmp_path):
    storage = JsonStorage(tmp_path)
    items = [{"isbn": "1", "title": "O'tkan kunlar"}]

    storage.save("books", items)

    assert storage.load("books") == items
    assert not (tmp_path / "books.json.tmp").exists()


def test_load_missing_collection_returns_empty_list(tmp_path):
    storage = JsonStorage(tmp_path)
    assert storage.load("nothing") == []


def test_load_corrupted_json_raises_storage_error(tmp_path):
    storage = JsonStorage(tmp_path)
    bad_file = tmp_path / "books.json"
    bad_file.write_text("{noto'g'ri json", encoding="utf-8")

    with pytest.raises(StorageError, match="books.json"):
        storage.load("books")


def test_invalid_collection_name_raises_value_error(tmp_path):
    storage = JsonStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.load("../books")

    with pytest.raises(ValueError):
        storage.save("dir/books", [])