# Vazifa: Flask web interfeys

Talaba: G'ulomov Izatillo
Fayllar: `library/web/app.py`, `library/web/templates/`
Branch: `feature/izatillo-flask-web`

Hamma konsolda ishlashni yoqtirmaydi. Sen kutubxonaga brauzerdagi ko'rinishni yasaysan. Backend qismi (kitoblar, a'zolar, ijara) boshqalar tomonidan yoziladi, sen esa ularni chiroyli sayt qilib ko'rsatasan.

## Nimaga tayanasan

Ilxom `library/core.py` da `Library` klassini yozyapti. Uning ichidagi tuzilish oldindan belgilangan (faylning tepasidagi izohga qara):

```python
lib = Library()
lib.books      # BookService:   add_book, get_book, remove_book, list_books ...
lib.members    # MemberService: add_member, get_member, list_members ...
lib.loans      # LoanService:   borrow_book, return_book, active_loans ...
lib.history    # History:       last, get_by_member ...
```

Vazifa fayllarini ham o'qib chiq: 07 (BookService), 09 (MemberService), 16 (LoanService), ular qanday metodlar borligini aytadi. Backend tayyor bo'lguncha o'zingga kichik soxta `Library` yozib, sahifalarni shu bilan yasasang bo'ladi.

## Nima yozasan

`app.py` da Flask ilovasi va `create_app(library=None)` funksiyasi. `library` berilmasa o'zi `Library()` yaratadi (testda soxta `Library` berish uchun).

Sahifalar:

| Manzil | Nima qiladi |
|--------|-------------|
| `/` | bosh sahifa: nechta kitob, a'zo, hozir berilgan kitoblar, kechikkanlar |
| `/books` | kitoblar jadvali, qidiruv qutisi (`?q=...`), saralash (`?sort=title`) |
| `/books/add` | kitob qo'shish formasi (GET - forma, POST - saqlash) |
| `/books/<isbn>/delete` | kitobni o'chirish (POST) |
| `/members` | a'zolar ro'yxati va yangi a'zo qo'shish formasi |
| `/members/<id>` | a'zoning ma'lumoti va u olib turgan kitoblar |
| `/borrow` | a'zo va kitobni tanlab kitob berish formasi |
| `/return/<loan_id>` | kitobni qaytarib olish (POST), jarima bo'lsa ko'rsatilsin |

## Talablar

- Shablonlar `templates/` papkasida. Bitta `base.html` (menyu, umumiy dizayn) va qolganlari `{% extends %}` qilsin. Takrorlanuvchi kod bo'lmasin.
- Backend xato ko'tarsa (`LibraryError` va undan tug'ilganlar) sahifa yiqilmasin, foydalanuvchiga xabar ko'rinsin (`flash()` ishlat).
- Formada noto'g'ri ma'lumot kiritilsa forma qayta chiqsin va yozganlari yo'qolmasin.
- O'chirish va qaytarish amallari GET orqali emas, POST orqali bo'lsin.
- Dizaynni o'zing tanla (oddiy CSS, xohlasang Bootstrap CDN). Telefonda ham yomon ko'rinmasin.
- `python -m library.web.app` bilan ishga tushsin (`if __name__ == "__main__":` blok).

## Qo'shimcha (ixtiyoriy)

- Kechikkan kitoblar qizil bilan ajralib tursin.
- `/api/books` - kitoblar ro'yxatini JSON qilib qaytarsin.
- `tests/test_web.py` - Flask `test_client()` bilan sahifalar 200 qaytarishini tekshir.

## Topshirish

Branchni push qil va `main` ga Pull Request och. PR'ga sayt ko'rinishidan skrinshot qo'sh.






salom domla