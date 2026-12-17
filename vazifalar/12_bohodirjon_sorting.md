# Vazifa: saralash

Talaba: Qo'ldashev Bohodirjon
Fayl: `library/services/sorting.py`
Branch: `feature/bohodirjon-sorting`

Kitoblar ro'yxatini nomi, muallifi yoki yili bo'yicha tartiblab ko'rsatish kerak. Funksiyalar ro'yxatni qabul qiladi va tartiblangan YANGI ro'yxat qaytaradi (asl ro'yxat o'zgarmasin).

## Nima yozasan

- `sort_books(books, key="title", reverse=False)` - `key` quyidagilardan biri: `"title"`, `"author"`, `"year"`, `"available"`. Boshqa narsa kelsa `ValueError`. Matn bo'yicha saralashda katta-kichik harf farq qilmasin (`"bobur"` va `"Bobur"`).
- `sort_by_multiple(books, keys)` - bir nechta kalit bo'yicha: `sort_by_multiple(books, ["author", "year"])` avval muallif, bir xil muallifda yil bo'yicha.
- `sort_members(members, key="full_name", reverse=False)` - a'zolar uchun. Kalitlar: `"full_name"`, `"member_id"`, `"books_count"` (olib turgan kitoblari soni, `len(m.borrowed_isbns)`).
- `top_available(books, n=5)` - javonda eng ko'p nusxasi bor `n` ta kitob.
- `my_sort(numbers)` - oddiy sonlar ro'yxatini o'zing yozgan algoritm bilan (bubble sort yoki selection sort) saralaydi. `sorted()` ishlatma. Maqsadi algoritmni tushunish.

## Qoidalar

- Asl ro'yxat o'zgarmasligini tekshir: `copy` yoki `sorted()` ishlat (`list.sort()` asl ro'yxatni o'zgartiradi).
- Bo'sh ro'yxatda xato bermasin.
- `key=lambda ...` ni tushunib yoz. Tushunmasang so'ra, birga ko'ramiz.

## O'zing tekshirib ko'r

```python
print(my_sort([5, 2, 9, 1]))            # [1, 2, 5, 9]
print(my_sort([]))                      # []
```

Kitoblar uchun vaqtinchalik oddiy klass bilan sina, keyin Oybek'ning Book klassi tayyor bo'lgach u bilan ham tekshir.

## Ixtiyoriy

`my_sort` ga ikkinchi usulni (masalan insertion sort) ham yoz va 1000 ta tasodifiy sonda qaysi biri tez ekanini `time` bilan o'lchab ko'r.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
