# Vazifa: integratsiya, konsol dastur va testlar

Talaba: Qodirov Ilxom
Fayllar: `library/core.py`, `main.py`, `tests/`, `.github/workflows/tests.yml`
Branch: `feature/ilxom-core`

Senga eng mas'uliyatli ish tushdi: hamma yozgan qismni bitta ishlaydigan dasturga aylantirish va uning sifatini nazorat qilish. Jamoadagi boshqalar bir-biriga bog'liq, sen esa hammasini yig'asan. Shuning uchun boshqalarning vazifalarini (`vazifalar/` papkasi) o'qib chiq.

## 1-qism: testlar uchun asos (birinchi shuni qil)

Boshqalar test yozishni boshlashidan oldin ularga yo'l tayyorlab ber:

- `tests/conftest.py` da umumiy `fixture`lar: soxta xotiradagi storage (`FakeStorage`, `load` va `save` bilan), bir nechta tayyor kitob va a'zolar.
- `.github/workflows/tests.yml` - har bir Pull Request'da `pytest` avtomatik ishlaydi (Python 3.11, `pip install -r requirements.txt`).
- `pytest.ini` yoki `pyproject.toml` kerak bo'lsa qo'sh.

Buni birinchi bo'lib alohida PR qilib yubor, qolganlar shunga tayanadi.

## 2-qism: Library klassi (`library/core.py`)

Faylning tepasida talab qilingan tuzilish yozilgan, uni o'zgartirma, chunki Izatillo shunga qarab web yozyapti:

```python
lib = Library(storage=None)
lib.books, lib.members, lib.loans, lib.history
```

`storage` berilmasa `JsonStorage("data")` ishlatilsin. Servislarni to'g'ri tartibda yarat (`LoanService` ga `BookService`, `MemberService`, `History` kerak). Bundan tashqari:

- `Library.from_config(path)` yoki muhit o'zgaruvchisi orqali JSON yoki SQLite'dan birini tanlash imkoni (`LIBRARY_STORAGE=sqlite`). Kod ichida o'zgartirishsiz almashsin.
- `lib.summary()` - kutubxona haqida qisqa statistika (Risolat yozgan `stats.py` dan foydalanib).

## 3-qism: konsol dastur (`main.py`)

`library/utils/menu.py` dagi funksiyalardan (`choose_menu`, `ask_int`, `ask_text`, `ask_yes_no`) va `formatters.py` dan foydalanib to'liq menyu:

1. Kitob qo'shish
2. Kitoblar ro'yxati (saralash bilan)
3. Kitob qidirish
4. A'zo qo'shish
5. A'zolar ro'yxati
6. Kitob berish
7. Kitob qaytarish
8. Kechikkanlar va jarimalar
9. Statistika
0. Chiqish

Talablar: dastur kutilgan xatolarda (`LibraryError`) yiqilmasin, xabarni chiroyli chiqarib menyuga qaytsin. Kutilmagan xatolar logger orqali faylga yozilsin.

## 4-qism: integratsiya testlari

`tests/test_integration.py`: kitob qo'shish, a'zo qo'shish, kitob berish, qaytarish butun zanjirini xotiradagi storage bilan tekshir. Jarimali holatni ham sinab ko'r (soxta sana bilan).

## 5-qism: Pull Request'larni ko'rish

Boshqalar PR ochgach senga ham ko'rsatiladi. Men asosiy tekshiruvni o'zim qilaman, lekin sen 2-3 ta PR'ni ko'rib chiq va izoh yoz: nomlar vazifa faylidagi bilan mosmi, testlar bormi, ortiqcha fayllar commit bo'lib ketmaganmi. Bu real jamoa ishining muhim qismi.

## Topshirish

Qismlarni alohida PR qilib yubor (1-qism alohida, qolganlari alohida). Katta bitta PR emas, kichik va tushunarli PR'lar yaxshi.
