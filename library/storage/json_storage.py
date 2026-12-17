"""JSON fayllarda saqlash. Mas'ul: Abdulaziz (vazifalar/11_abdulaziz_json_storage.md)"""

"""JSON fayllarda saqlash. Mas'ul: Abdulaziz (vazifalar/11_abdulaziz_json_storage.md)"""

import json
import os
from pathlib import Path
from typing import Any

from library.storage.base import Storage
from library.utils.exceptions import StorageError


class JsonStorage(Storage):
    """JSON fayllar asosida ma'lumotlarni saqlash va o'qish klassi."""

    def __init__(self, folder: str | Path = "data") -> None:
        self.folder = Path(folder)

    def _validate_collection(self, collection: str) -> None:
        if (
            not isinstance(collection, str)
            or not collection.strip()
            or "/" in collection
            or "\\" in collection
            or ".." in collection
        ):
            raise ValueError(
                f"Noto'g'ri collection nomi: '{collection}'. '/' yoki '..' ishlatish mumkin emas."
            )

    def _collection_path(self, collection: str) -> Path:
        self._validate_collection(collection)
        return self.folder / f"{collection}.json"

    def load(self, collection: str) -> list[dict[str, Any]]:
        file_path = self._collection_path(collection)

        if not file_path.exists():
            return []

        try:
            with file_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise StorageError(
                f"JSON fayl buzilgan ({file_path}): {exc}"
            ) from exc
        except OSError as exc:
            raise StorageError(
                f"Faylni o'qishda xatolik ({file_path}): {exc}"
            ) from exc

        if not isinstance(data, list):
            raise StorageError(
                f"JSON fayl tuzilmasi noto'g'ri (ro'yxat kutilgan): {file_path}"
            )

        return data

    def save(self, collection: str, items: list[dict[str, Any]]) -> None:
        file_path = self._collection_path(collection)

        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            tmp_path = file_path.with_name(f"{file_path.name}.tmp")

            with tmp_path.open("w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())

            os.replace(tmp_path, file_path)
        except OSError as exc:
            raise StorageError(
                f"Faylga yozishda xatolik ({file_path}): {exc}"
            ) from exc