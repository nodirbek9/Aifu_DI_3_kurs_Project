# Vazifa: xatolar va logger

Talaba: Yusupov Umidjon
Fayllar: `library/utils/exceptions.py`, `library/utils/logger.py`
Branch: `feature/umidjon-exceptions`

Dasturda biror narsa noto'g'ri ketganda foydalanuvchiga tushunarli xabar chiqishi kerak, ya'ni "Traceback..." emas, "Bunday ISBN li kitob topilmadi: 123". Buning uchun o'zimizning xato klasslarimiz bor. Hozir ular bo'sh, sen ularni to'ldirasan. Logger esa nima bo'layotganini faylga yozib boradi.

## 1-qism: exceptions.py

Fayl ichida klasslar tayyor turibdi:
`LibraryError`, `ValidationError`, `DuplicateError`, `BookNotFoundError`, `MemberNotFoundError`, `BookNotAvailableError`, `LoanError`, `StorageError`.

MUHIM: bu nomlarni va `LibraryError` dan meros olishni o'zgartirma. Boshqalar allaqachon shu nomlar bilan import qilishyapti.

Qilish kerak:

- `LibraryError` ga `message` va `code` (qisqa matn, masalan `"BOOK_NOT_FOUND"`) atributlari qo'sh. `str(error)` tushunarli xabar qaytarsin.
- `BookNotFoundError(isbn)` va `BookNotAvailableError(isbn)` ISBN qabul qilsin va xabarga qo'shsin: `"Kitob topilmadi: 978..."`.
- `MemberNotFoundError(member_id)` ham xuddi shunday.
- `DuplicateError(what, key)` - masalan `DuplicateError("Kitob", "978...")` -> `"Kitob allaqachon mavjud: 978..."`.
- `ValidationError(field, reason)` - `"year: 3000 noto'g'ri"` ko'rinishida.
- Xabarlar o'zbekcha bo'lsin.
- Har bir xatoga standart xabar bering, `raise LoanError()` argumentsiz ham ishlasin.

Muhim: konstruktorlar boshqalar chaqirganda buzilmasin. Boshqalar hozir `raise BookNotFoundError(isbn)` yoki `raise LoanError("matn")` deb yozishadi. Ikkala holat ham ishlashini ta'minla.

## 2-qism: logger.py

- `get_logger(name="library")` - `logging` modulidan foydalanib logger qaytaradi. Xabarlar `data/library.log` fayliga yozilsin, format: `2025-03-05 14:30:12 | INFO | matn`.
- Logger bir necha marta chaqirilsa har safar yangi handler qo'shmasin (log qatorlari ikki marta chiqib qolmasin).
- `log_error(error)` - xatoni `ERROR` darajasida yozadi.

## O'zing tekshirib ko'r

```python
from library.utils.exceptions import BookNotFoundError, LibraryError
try:
    raise BookNotFoundError("978")
except LibraryError as e:
    print(e, e.code)
```

## Topshirish

Branchni push qil va `main` ga Pull Request och.
