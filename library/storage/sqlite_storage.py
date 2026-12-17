"""SQLite'da saqlash. Mas'ul: Mahmud (vazifalar/17_mahmud_sqlite_storage.md)"""

import json
import re
import sqlite3
import threading
from pathlib import Path
from typing import Any

from library.storage.base import Storage
from library.utils.exceptions import StorageError


_COLLECTION_RE = re.compile(r"^[a-zA-Z0-9_]+$")


class SqliteStorage(Storage):
    """Storage interfeysini saqlagan holda SQLite'da ma'lumot saqlash klassi."""

    def __init__(self, db_path: str | Path = "data/library.db") -> None:
        self.db_path = Path(db_path)
        if self.db_path.parent:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn: sqlite3.Connection | None = None
        self._ensure_table()

    def _connect(self) -> sqlite3.Connection:
        if self._conn is None:
            try:
                self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
            except sqlite3.Error as exc:
                raise StorageError(f"SQLite bazasiga ulanishda xatolik: {exc}") from exc
        return self._conn

    def _validate_collection(self, collection: str) -> None:
        if not isinstance(collection, str) or not _COLLECTION_RE.match(collection):
            raise ValueError(
                f"Noto'g'ri kolleksiya nomi: {collection!r}. "
                "Faqat harflar, raqamlar va pastki chiziq (_) ruxsat etiladi."
            )

    def _ensure_table(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                with conn:
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS records (
                            collection TEXT NOT NULL,
                            position INTEGER NOT NULL,
                            data TEXT NOT NULL,
                            PRIMARY KEY (collection, position)
                        )
                        """
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"SQLite jadvalini yaratishda xatolik: {exc}") from exc

    def load(self, collection: str) -> list[dict[str, Any]]:
        """Kolleksiyadagi barcha yozuvlarni saqlangan tartibda yuklash."""
        self._validate_collection(collection)
        self._ensure_table()
        with self._lock:
            conn = self._connect()
            try:
                cursor = conn.execute(
                    "SELECT data FROM records WHERE collection = ? ORDER BY position ASC",
                    (collection,),
                )
                rows = cursor.fetchall()
                return [json.loads(row[0]) for row in rows]
            except (sqlite3.Error, json.JSONDecodeError) as exc:
                raise StorageError(
                    f"'{collection}' kolleksiyasini yuklashda xatolik: {exc}"
                ) from exc

    def save(self, collection: str, items: list[dict[str, Any]]) -> None:
        """Kolleksiyadagi barcha yozuvlarni bitta tranzaksiyada almashtirish."""
        self._validate_collection(collection)
        self._ensure_table()
        with self._lock:
            conn = self._connect()
            try:
                serialized = [
                    (collection, idx, json.dumps(item, ensure_ascii=False))
                    for idx, item in enumerate(items)
                ]
                with conn:
                    conn.execute(
                        "DELETE FROM records WHERE collection = ?", (collection,)
                    )
                    if serialized:
                        conn.executemany(
                            "INSERT INTO records (collection, position, data) VALUES (?, ?, ?)",
                            serialized,
                        )
            except sqlite3.Error as exc:
                raise StorageError(
                    f"'{collection}' kolleksiyasini saqlashda xatolik: {exc}"
                ) from exc

    def close(self) -> None:
        """SQLite ulanishini yopish."""
        with self._lock:
            if self._conn is not None:
                self._conn.close()
                self._conn = None

    def __enter__(self) -> "SqliteStorage":
        self._connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()
