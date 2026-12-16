# Vazifa: Book klassi

Talaba: Ergashaliyev Oybek
Fayl: `library/models/book.py`
Branch: `feature/oybek-book`

Sen kutubxonaning eng asosiy qismini yozasan, ya'ni kitobning o'zini. Boshqa hamma modul (qidiruv, saralash, ijara) sening Book klassingdan foydalanadi, shuning uchun uni birinchi bo'lib tugatsang yaxshi bo'ladi.

## Nima yozasan

`Book` klassi, quyidagi parametrlar bilan:

```python
Book(isbn, title, author, year, copies=1)
```

Atributlar: `isbn`, `title`, `author`, `year`, `copies` (jami nusxa), `available` (hozir javonda turgan nusxa). Boshida `available` `copies` ga teng.

Metodlar:

- `borrow()` - `available` ni 1 ga kamaytiradi. Agar `available` 0 bo'lsa `BookNotAvailableError` ko'taradi (`library/utils/exceptions.py` dan import qil).
- `give_back()` - `available` ni 1 ga oshiradi. `copies` dan oshib ketmasligi kerak, oshsa `ValueError`.
- `is_available()` - `True` yoki `False` qaytaradi.
- `to_dict()` - kitobni oddiy dict qilib qaytaradi (JSON'ga yozish uchun). Ichida `isbn`, `title`, `author`, `year`, `copies`, `available` bo'lsin.
- `from_dict(data)` - `@classmethod`. Yuqoridagi dict'dan Book yaratadi. `available` ni ham tiklashi kerak.
- `__str__` - masalan: `"Alisher Navoiy - Xamsa (1485), 2/3 mavjud"`
- `__eq__` - ikkita kitob ISBN bir xil bo'lsa teng hisoblansin.

## Qoidalar

- `copies` 1 dan kichik bo'lmasin, bo'lsa `ValueError`.
- `title` va `author` bo'sh bo'lmasin. Boshidagi va oxiridagi bo'sh joylarni `strip()` bilan olib tashla.
- `year` butun son bo'lsin.

## O'zing tekshirib ko'r

```python
from library.models.book import Book

b = Book("9780132350884", "Clean Code", "Robert Martin", 2008, copies=2)
b.borrow()
print(b)                  # 1/2 mavjud
b.borrow()
b.borrow()                # xato ko'tarilishi kerak
d = b.to_dict()
b2 = Book.from_dict(d)
print(b == b2)            # True
```

## Topshirish

Branchni push qil va `main` ga Pull Request och. PR tavsifiga nima qilganingni 2-3 gap bilan yoz.
