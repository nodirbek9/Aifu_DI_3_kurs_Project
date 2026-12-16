# Vazifa: Loan klassi

Talaba: Nabixo'jayeva Nigora
Fayl: `library/models/loan.py`
Branch: `feature/nigora-loan`

Kitob berilganda bitta "ijara yozuvi" paydo bo'ladi: kim, qaysi kitobni, qachon oldi, qachongacha qaytarishi kerak. Shu yozuvni Loan klassi ifodalaydi. Jarima (Adhambek) va kitob berish servisi (Shamshod) senga tayanadi, shuning uchun shu hafta ichida tayyor qilishga harakat qil.

## Nima yozasan

Fayl boshida `LOAN_DAYS = 14` konstantasi bor.

```python
Loan(loan_id, isbn, member_id, borrowed_at, due_date=None, returned_at=None)
```

`borrowed_at`, `due_date`, `returned_at` bu `datetime.date` obyektlari. `due_date` berilmasa avtomatik `borrowed_at + LOAN_DAYS` kun bo'lsin (`timedelta` dan foydalan).

Metodlar va xossalar:

- `is_returned()` - `returned_at` bo'sh bo'lmasa `True`.
- `is_overdue(today=None)` - qaytarilmagan va muddati o'tgan bo'lsa `True`. `today` berilmasa bugungi sana. (`today` parametri test qilish uchun kerak: har safar bugungi kunga bog'lanib qolmaysan.)
- `days_overdue(today=None)` - necha kun kechikkan. Kechikmagan bo'lsa 0. Qaytarilgan bo'lsa qaytarilgan kun bo'yicha hisobla (`returned_at` - `due_date`), qaytarilmagan bo'lsa `today` bo'yicha.
- `days_left(today=None)` - muddatgacha necha kun qoldi (kechikkan bo'lsa 0).
- `close(on=None)` - kitob qaytarildi deb belgilaydi, `returned_at` ga sanani yozadi. Allaqachon qaytarilgan bo'lsa `LoanError` ko'tar (`library/utils/exceptions.py`). `on` berilmasa bugungi sana. `on` `borrowed_at` dan oldin bo'lsa `ValueError`.
- `to_dict()` va `from_dict(data)` (`@classmethod`) - JSON'ga yozish uchun sanalarni `"2025-03-05"` (ISO) matniga o'tkaz, qaytarishda yana `date` qil (`date.isoformat()` va `date.fromisoformat()`). `returned_at` `None` bo'lsa `None` bo'lib qolsin.
- `__str__` - masalan `"Ijara #7: kitob 978..., a'zo #3, muddat 19.03.2025"`.

## Qoidalar

- `due_date` `borrowed_at` dan oldin bo'lmasin (`ValueError`).
- Sanalar `date` bo'lsin, `datetime` emas.

## O'zing tekshirib ko'r

```python
from datetime import date
from library.models.loan import Loan

l = Loan(1, "111", 5, date(2025, 3, 1))
print(l.due_date)                        # 2025-03-15
print(l.is_overdue(date(2025, 3, 20)))   # True
print(l.days_overdue(date(2025, 3, 20))) # 5
l.close(date(2025, 3, 18))
print(l.days_overdue())                  # 3
```

## Test

`tests/test_loan.py` fayl och va pytest bilan kamida 5 ta test yoz (to'g'ri holat, kechikish, ikki marta yopish, to_dict/from_dict).

## Topshirish

Branchni push qil va `main` ga Pull Request och.
