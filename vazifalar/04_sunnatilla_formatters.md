# Vazifa: chiroyli chiqarish

Talaba: Xamidullayev Sunnatilla
Fayl: `library/utils/formatters.py`
Branch: `feature/sunnatilla-formatters`

Konsolda kitoblar ro'yxati chiroyli jadval bo'lib chiqsa foydalanuvchiga qulay. Sen shu chiqarishni tayyorlaysan. Funksiyalar matn (`str`) qaytaradi, o'zlari `print` qilmaydi. Print qilishni asosiy dastur qiladi.

## Nima yozasan

- `format_date(d)` - `datetime.date` ni `"05.03.2025"` ko'rinishiga o'tkazadi. `None` kelsa `"-"` qaytarsin.
- `format_book(book)` - bitta kitobni bir qatorda: `"9780132350884 | Clean Code | Robert Martin | 2008 | 1/2"`. Oxirgi son: mavjud/jami.
- `format_member(member)` - bitta a'zo bir qatorda: `"#1 | Aliyev Vali | +998901234567"`.
- `books_table(books)` - kitoblar ro'yxatidan jadval. Ustunlar: ISBN, Nomi, Muallif, Yil, Mavjud. Ustun kengligi eng uzun qiymatga qarab moslansin. Birinchi qator sarlavha, ikkinchisi chiziq (`-----`). Ro'yxat bo'sh bo'lsa `"Kitoblar topilmadi."`
- `members_table(members)` - xuddi shunday a'zolar uchun: ID, F.I.Sh., Telefon, Kitoblar soni.
- `money(amount)` - so'mni o'qishga qulay qiladi: `15000` -> `"15 000 so'm"`.

## Qoidalar

- Book va Member klasslarini Oybek va Buroxila yozyapti. Ular tayyor bo'lguncha o'zingga vaqtincha oddiy klass yoki `types.SimpleNamespace` bilan test qil. Faqat atribut nomlari muhim: `isbn`, `title`, `author`, `year`, `copies`, `available`, `member_id`, `full_name`, `phone`, `borrowed_isbns`.
- Jadval ustunlarini `ljust()` yoki f-string (`f"{x:<20}"`) bilan tekisla.

## Misol natija

```
ISBN          | Nomi       | Muallif       | Yil  | Mavjud
--------------+------------+---------------+------+-------
9780132350884 | Clean Code | Robert Martin | 2008 | 1/2
```

## Topshirish

Branchni push qil va `main` ga Pull Request och. PR'ga yuqoridagiga o'xshash natija chiqayotganini ko'rsatadigan misol qo'sh.
