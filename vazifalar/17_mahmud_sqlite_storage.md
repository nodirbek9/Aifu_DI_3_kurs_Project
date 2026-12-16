# Vazifa: SQLite'da saqlash

Talaba: Gafurov Mahmud
Fayllar: `library/storage/sqlite_storage.py`, `scripts/json_to_sqlite.py`
Branch: `feature/mahmud-sqlite-storage`

Hozir Abdulaziz ma'lumotlarni JSON fayllarda saqlaydigan klass yozyapti. Kutubxona kattalashsa JSON sekin va noqulay bo'ladi, shuning uchun sen xuddi shu vazifani SQLite bilan bajaradigan klass yozasan. Dastur qaysi birini ishlatishini o'zgartirish juda oson bo'lishi kerak. Servislar farqini sezmasligi kerak.

## 1-qism: SqliteStorage

`library/storage/base.py` ni o'qi. Unda `Storage` abstrakt klassi bor (`load` va `save`). Sen shu interfeysni to'liq saqlab:

```python
class SqliteStorage(Storage):
    def __init__(self, db_path="data/library.db"): ...
    def load(self, collection): ...
    def save(self, collection, items): ...
```

Ikki yo'l bor, ikkalasini ham o'ylab ko'r va bittasini tanla:

- **A:** har bir collection uchun alohida jadval, ustunlar dict kalitlariga qarab (`books`: isbn, title, author, year, copies, available).
- **B:** bitta umumiy jadval `records(collection TEXT, position INTEGER, data TEXT)`, `data` ichida har bir dict JSON matn bo'lib turadi.

A to'g'riroq (SQL bilan qidirish mumkin), lekin ustunlarni oldindan bilish kerak va yangi maydon qo'shilsa jadvalni o'zgartirish kerak. B oddiyroq, lekin SQLite'ning imkoniyatlaridan foydalanmaydi. Qaysini tanlaganingni va sababini PR tavsifida yoz. Tanlov o'zingniki, ikkalasi ham qabul.

## Talablar

- `load` bo'sh bo'lsa `[]` qaytaradi, jadval yo'q bo'lsa o'zi yaratadi.
- `save` eski ma'lumotni almashtiradi va bitta tranzaksiyada ishlaydi: yarim yozilib qolmasin (`with conn:`).
- SQL'ga qiymatlarni f-string bilan emas, `?` parametr bilan ber (SQL injection'dan saqlanish). Jadval nomini collection'dan olsang uni oldindan tekshir (faqat harf, raqam va `_`), aks holda `ValueError`.
- Xatolarni (`sqlite3.Error`) `StorageError` ga o'rab ko'tar (`library/utils/exceptions.py`).
- Ulanishni to'g'ri yop (`close()` metodi yoki context manager).
- `load` dan qaytgan dict'lar `save` ga berilganlar bilan aynan bir xil bo'lsin (tur ham: son son bo'lib, matn matn bo'lib qolsin).

## 2-qism: ko'chirish skripti

`scripts/json_to_sqlite.py`: `data/*.json` fayllarni o'qib `data/library.db` ga ko'chiradi. Buyruq qatori argumentlari bilan: `python scripts/json_to_sqlite.py --json-dir data --db data/library.db`. Qaysi collection'dan nechta yozuv ko'chirilganini chiqarsin. `argparse` ishlat.

## 3-qism: test

`tests/test_sqlite_storage.py`: pytest'ning `tmp_path` fixture'i bilan vaqtinchalik DB yaratib `save` -> `load` aylanishini, bo'sh collection'ni va yomon nomli collection'ni tekshir. JSON va SQLite storage bir xil natija berishini ham tekshir (Abdulaziz tugatgach).

## Topshirish

Branchni push qil va `main` ga Pull Request och.
