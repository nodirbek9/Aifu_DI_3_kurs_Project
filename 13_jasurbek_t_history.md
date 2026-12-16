# Vazifa: amallar tarixi

Talaba: Turdiqulov Jasurbek
Fayl: `library/services/history.py`
Branch: `feature/jasurbek-t-history`

Kutubxonada "kim qachon qaysi kitobni oldi, qachon qaytardi" degan yozuvlar saqlanib borishi kerak. Sen shu tarix daftarini yozasan. Kimdir kitob olsa yoki qaytarsa ijara servisi senga xabar beradi, sen yozib qo'yasan.

## Nima yozasan

```python
class History:
    def __init__(self, storage): ...
```

`storage` bu `library/storage/base.py` dagi interfeys (`load(name)` va `save(name, items)`). Tarixni `"history"` nomi bilan saqlaysan.

Har bir yozuv oddiy dict:

```python
{"time": "2025-03-05 14:30:12", "action": "borrow", "isbn": "978...", "member_id": 3}
```

Metodlar:

- `add_record(action, isbn, member_id)` - yangi yozuv qo'shadi va darrov saqlaydi. Vaqtni o'zing `datetime.now()` bilan qo'y. `action` faqat `"borrow"`, `"return"`, `"add_book"`, `"remove_book"` bo'lishi mumkin, boshqasi kelsa `ValueError`. `member_id` ba'zan bo'lmaydi (`add_book` da), shuning uchun `None` bo'lishi mumkin.
- `get_all()` - hamma yozuvlar (eng yangisi birinchi).
- `get_by_member(member_id)` - shu a'zoga tegishlilari.
- `get_by_isbn(isbn)` - shu kitobga tegishlilari.
- `get_by_action(action)` - faqat bitta turdagi amallar.
- `last(n=10)` - oxirgi `n` ta yozuv.
- `count_by_action()` - `{"borrow": 12, "return": 9}` ko'rinishida hisob.
- `clear()` - tarixni tozalaydi.

## Qoidalar

- `get_*` funksiyalari ichki ro'yxatning o'zini emas, nusxasini qaytarsin (tashqarida o'zgartirib yuborishmasin).
- Test uchun soxta storage:

```python
class FakeStorage:
    def __init__(self): self.data = {}
    def load(self, name): return self.data.get(name, [])
    def save(self, name, items): self.data[name] = items
```

## O'zing tekshirib ko'r

```python
h = History(FakeStorage())
h.add_record("borrow", "111", 1)
h.add_record("return", "111", 1)
print(h.last(1))
print(h.count_by_action())
```

## Topshirish

Branchni push qil va `main` ga Pull Request och.
