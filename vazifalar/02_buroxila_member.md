# Vazifa: Member klassi

Talaba: Nishonboyeva Buroxila
Fayl: `library/models/member.py`
Branch: `feature/buroxila-member`

Kutubxonada kitob oluvchi odam, ya'ni a'zo, uchun klass yozasan. Bu Oybek yozayotgan Book klassiga juda o'xshash, lekin ichida bir qiziq joyi bor: a'zo qaysi kitoblarni olib turganini ham eslab qoladi.

## Nima yozasan

```python
Member(member_id, full_name, phone, email)
```

Atributlar: `member_id` (butun son), `full_name`, `phone`, `email`, va `borrowed_isbns` (bo'sh ro'yxat, a'zo hozir olib turgan kitoblar ISBN'lari).

Faylning tepasida `MAX_BOOKS = 3` konstantasi allaqachon turibdi. Undan foydalan.

Metodlar:

- `can_borrow()` - agar a'zo `MAX_BOOKS` tadan kam kitob olib turgan bo'lsa `True`.
- `add_book(isbn)` - ISBN ni `borrowed_isbns` ga qo'shadi. Limit to'lgan bo'lsa `LoanError` ko'taradi. Bir xil kitobni ikkinchi marta olishga ham ruxsat berma (`LoanError`).
- `remove_book(isbn)` - ro'yxatdan olib tashlaydi. Bunday kitob yo'q bo'lsa `LoanError`.
- `to_dict()` va `from_dict(data)` (`@classmethod`) - JSON uchun.
- `__str__` - masalan `"#5 Aliyev Vali (+998901234567)"`.

Xatolar `library/utils/exceptions.py` da turibdi, import qilib ishlat.

## Qoidalar

- `full_name` bo'sh bo'lmasin (`strip()` qil), bo'sh bo'lsa `ValueError`.
- `phone` va `email` ni hozircha tekshirma. Buni Fayzulloh validators.py da yozyapti, keyin ulanadi.

## O'zing tekshirib ko'r

```python
from library.models.member import Member

m = Member(1, "Aliyev Vali", "+998901234567", "vali@mail.com")
m.add_book("111")
m.add_book("222")
m.add_book("333")
print(m.can_borrow())     # False
m.add_book("444")         # xato bo'lishi kerak
```

## Topshirish

Branchni push qil va `main` ga Pull Request och.
