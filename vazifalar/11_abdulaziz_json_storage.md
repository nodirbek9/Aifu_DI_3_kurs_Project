# Vazifa: JSON'da saqlash

Talaba: Komiljonov Abdulaziz
Fayl: `library/storage/json_storage.py`
Branch: `feature/abdulaziz-json-storage`

Dastur yopilsa ma'lumotlar yo'qolmasligi kerak. Hozircha hammasini JSON fayllarda saqlaymiz. Sen shu qismni yozasan. Bu juda muhim modul, chunki keyin boshqa servislarning hammasi sendan foydalanadi.

## Nima yozasan

`library/storage/base.py` ni ochib o'qi. Unda `Storage` degan abstrakt klass bor, ichida ikkita metod: `load` va `save`. Sen shu klassdan meros olib `JsonStorage` yozasan:

```python
from library.storage.base import Storage

class JsonStorage(Storage):
    def __init__(self, folder="data"): ...
    def load(self, collection): ...
    def save(self, collection, items): ...
```

- Har bir collection alohida faylda: `data/books.json`, `data/members.json`, `data/loans.json`.
- `load("books")` fayldan ro'yxatni o'qib qaytaradi. Fayl hali yo'q bo'lsa bo'sh ro'yxat `[]` qaytar (xato emas).
- `save("books", items)` ro'yxatni faylga yozadi. Eski ma'lumot almashtiriladi.
- Papka yo'q bo'lsa o'zing yarat (`os.makedirs(..., exist_ok=True)` yoki `pathlib`).

## Qoidalar

- `encoding="utf-8"` va `ensure_ascii=False` ishlat, aks holda o'zbekcha harflar (`o'`, `g'`) `ʻ` bo'lib yoziladi. Fayl odam o'qiy oladigan bo'lsin: `indent=2`.
- Fayl buzilgan bo'lsa (JSON noto'g'ri) `StorageError` ko'tar (`library/utils/exceptions.py`) va xabarda qaysi fayl ekanini yoz.
- `save` yozish paytida dastur uzilib qolsa fayl buzilib qolishi mumkin. Avval vaqtinchalik faylga (`books.json.tmp`) yozib, keyin `os.replace()` bilan asl fayl o'rniga qo'yish yaxshi usul. Shuni qil.
- Collection nomida `/` yoki `..` bo'lsa `ValueError` ko'tar (boshqa papkaga yozib yubormasligi uchun).

## O'zing tekshirib ko'r

```python
from library.storage.json_storage import JsonStorage

s = JsonStorage("test_data")
s.save("books", [{"isbn": "1", "title": "O'tkan kunlar"}])
print(s.load("books"))     # o'zbekcha harflar to'g'ri chiqishi kerak
print(s.load("nothing"))   # []
```

Tekshirib bo'lgach `test_data` papkasini o'chirib tashla va uni commit qilma.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
