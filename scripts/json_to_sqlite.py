"""JSON'dan SQLite'ga ko'chirish. Mas'ul: Mahmud (vazifalar/17_mahmud_sqlite_storage.md)"""
import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from library.storage.sqlite_storage import SqliteStorage


def load_json_collection(file_path: Path) -> list[dict]:
    """Read a JSON file and validate that it contains a list of records."""
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            f"{file_path.name} ichida ro'yxat (list) bo'lishi kerak, "
            f"lekin {type(data).__name__} topildi."
        )
    return data


def migrate_json_to_sqlite(json_dir: Path, db_path: Path) -> dict[str, int]:
    """Migrate all .json collection files from json_dir into SQLite.

    Returns a dictionary mapping collection names to migrated record counts.
    """
    if not json_dir.exists() or not json_dir.is_dir():
        raise FileNotFoundError(f"JSON papkasi topilmadi: {json_dir}")

    json_files = sorted(json_dir.glob("*.json"))
    if not json_files:
        print(f"'{json_dir}' papkasida birorta ham .json fayl topilmadi.")
        return {}

    summary: dict[str, int] = {}
    with SqliteStorage(db_path=db_path) as storage:
        for file_path in json_files:
            collection = file_path.stem
            records = load_json_collection(file_path)
            storage.save(collection, records)
            summary[collection] = len(records)
            print(f"[OK] {collection}: {len(records)} ta yozuv ko'chirildi")

    return summary


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for the migration script."""
    parser = argparse.ArgumentParser(
        description="JSON kolleksiyalarini SQLite bazasiga ko'chirish skripti."
    )
    parser.add_argument(
        "--json-dir",
        type=Path,
        default=Path("data"),
        help="JSON fayllar joylashgan papka (standart: data)",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=Path("data/library.db"),
        help="Natija SQLite baza fayli yo'li (standart: data/library.db)",
    )
    return parser


def main() -> None:
    """Run JSON-to-SQLite migration from command line arguments."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        summary = migrate_json_to_sqlite(json_dir=args.json_dir, db_path=args.db)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"[XATO] {exc}", file=sys.stderr)
        sys.exit(1)

    total = sum(summary.values())
    print(f"Jami: {len(summary)} ta kolleksiya, {total} ta yozuv ({args.db})")


if __name__ == "__main__":
    main()
