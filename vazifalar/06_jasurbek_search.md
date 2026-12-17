# Vazifa: qidiruv

Talaba: Abdujalilov Jasurbek
Fayl: `library/services/search.py`
Branch: `feature/jasurbek-search`

Kutubxonada yuzlab kitob bo'lsa kerakli kitobni qidirib topish kerak. Sen qidiruv funksiyalarini yozasan. Funksiyalar kitoblar ro'yxatini parametr qilib oladi va mos kelganlarini yangi ro'yxat qilib qaytaradi. Hech qanday faylga yoki storage'ga tegmaydi.

## Nima yozasan

Kitob obyektida `title`, `author`, `year`, `isbn` atributlari bor (Oybek yozyapti).

- `search_by_title(books, text)` - nomida `text` qatnashgan kitoblar. Katta-kichik harf farqi bo'lmasin.
- `search_by_author(books, text)` - muallifi bo'yicha, xuddi shunday.
- `search_by_year(books, start, end=None)` - `end` berilmasa aynan shu yilda chiqqanlar, berilsa `start` dan `end` gacha (ikkalasi ham kiradi).
- `find_by_isbn(books, isbn)` - bitta kitob yoki `None` qaytaradi. ISBN dagi chiziqchalar farq qilmasin (`"978-0-13"` va `"978013"` bir xil).
- `search(books, query)` - umumiy qidiruv: `query` kitobning nomida, muallifida yoki ISBN'ida bo'lsa qaytaradi.
- `search_many(books, **filters)` - bir nechta shart bilan: `search_many(books, author="navoiy", year_from=1400)`. Qaysi shart berilmagan bo'lsa e'tiborga olinmasin.

## Qoidalar

- Qidiruv matni boshidagi/oxiridagi probellardan tozalansin.
- Bo'sh matn berilsa hamma kitobni qaytar.
- Asl ro'yxatni o'zgartirma, yangi ro'yxat qaytar.

## O'zing tekshirib ko'r

Book klassi tayyor bo'lguncha kichik vaqtinchalik klass yozib sinab ko'r:

```python
class B:
    def __init__(self, isbn, title, author, year):
        self.isbn, self.title, self.author, self.year = isbn, title, author, year

books = [B("1", "Xamsa", "Alisher Navoiy", 1485), B("2", "Boburnoma", "Bobur", 1530)]
print(len(search_by_author(books, "navoiy")))   # 1
```

## Ixtiyoriy

Foydalanuvchi "navoy" deb xato yozsa ham "Navoiy" topilsa zo'r bo'lardi. `difflib.get_close_matches` ga qarab ko'r.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
