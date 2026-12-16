# Vazifa: statistika

Talaba: G'aybullayeva Risolat
Fayl: `library/services/stats.py`
Branch: `feature/risolat-stats`

Kutubxona mudiri doim "nechta kitobimiz bor, eng ko'p kitobi qaysi muallifniki" kabi savollar beradi. Sen shu savollarga javob beradigan funksiyalar yozasan. Funksiyalar kitoblar ro'yxatini oladi va natijani qaytaradi. Faylga yoki storage'ga tegmaydi.

Kitob (Book) obyektida: `title`, `author`, `year`, `copies` (jami nusxa), `available` (hozir javonda).

## Nima yozasan

- `count_titles(books)` - nechta xil nomdagi kitob bor.
- `count_copies(books)` - jami nusxalar soni (`copies` yig'indisi).
- `count_available(books)` - hozir javonda turgan nusxalar soni.
- `count_borrowed(books)` - hozir o'quvchilarda turgan nusxalar soni.
- `books_per_author(books)` - dict: `{"Alisher Navoiy": 3, "Bobur": 1}`, ya'ni muallif va uning nechta nomdagi kitobi bor.
- `top_authors(books, n=3)` - eng ko'p kitobi bor `n` ta muallif, `[("Alisher Navoiy", 3), ...]` ko'rinishida, kamayish tartibida.
- `average_year(books)` - kitoblarning o'rtacha chiqqan yili (butun songa yaxlitla). Ro'yxat bo'sh bo'lsa `None`.
- `oldest_book(books)` va `newest_book(books)` - eng eski va eng yangi kitob, ro'yxat bo'sh bo'lsa `None`.
- `books_by_decade(books)` - dict: `{1480: 2, 1990: 5}` (o'nyillik boshi va nechta kitob).
- `summary(books)` - yuqoridagilarni bitta dict'ga yig'ib qaytaradi (`titles`, `copies`, `available`, `borrowed`, `top_author`).

## Qoidalar

- Bo'sh ro'yxatda dastur yiqilmasin (0 ga bo'lish, `max()` xatosi...).
- Muallif nomidagi katta-kichik harf va ortiqcha probel farq qilmasin: `"bobur"` va `"Bobur "` bitta muallif.
- `Counter` yoki `defaultdict` ishlatsang bo'ladi, lekin avval oddiy dict bilan yozib ko'r, tushunganingdan keyin almashtirsang bo'ladi.

## O'zing tekshirib ko'r

Book tayyor bo'lguncha vaqtinchalik oddiy klass bilan sina. Misol uchun 5-6 ta kitob yasab hamma funksiyani chaqir, bo'sh ro'yxat bilan ham chaqir.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
