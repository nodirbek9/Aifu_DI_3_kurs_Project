# Vazifa: jarima hisoblash

Talaba: Po'latov Adhambek
Fayl: `library/services/fine.py`
Branch: `feature/adhambek-fine`

Kitobni kech qaytargan odam jarima to'laydi. Jarima qoidalarini sen kodga solasan. Nigora yozayotgan Loan klassi kitob necha kun kechikkanini hisoblab beradi (`loan.days_overdue(today)`), sen esa shu kunlarni pulga aylantirasan.

## Qoidalar (shu qoidalar bo'yicha yoz)

- Har bir kechikkan kun uchun `FINE_PER_DAY` so'm (fayl boshida 1000 qilib qo'yilgan).
- Birinchi 2 kun kechirim davri. Bu kunlar uchun jarima yo'q. 3-kundan boshlab hisoblanadi, ya'ni 5 kun kechiksa 3 kun uchun jarima olinadi.
- Jarima kitob narxidan (yoki 50 000 so'mdan) ko'p bo'lmasin: `MAX_FINE = 50000` konstantasi.
- Kechikmagan bo'lsa jarima 0.

## Nima yozasan

- `calculate_fine(days_overdue)` - kun sonidan jarima summasini qaytaradi (butun son). Manfiy yoki noto'g'ri tur kelsa `ValueError`.
- `fine_for_loan(loan, today=None)` - Loan obyektidan jarimani hisoblaydi (`loan.days_overdue(today)` ni chaqiradi).
- `total_fines(loans, today=None)` - ro'yxatdagi hamma ijaralar jarimasi yig'indisi.
- `member_fines(loans, member_id, today=None)` - bitta a'zoning jami jarimasi. Loan'da `member_id` atributi bor.
- `has_unpaid_fines(loans, member_id, today=None)` - a'zoning qaytarilmagan va kechikkan kitobi bormi. Shamshod kitob berishdan oldin shuni tekshiradi.
- `fine_report(loans, today=None)` - kechikkan har bir ijara uchun `(loan_id, member_id, days, fine)` kortejlar ro'yxati, jarima kamayish tartibida.

## O'zing tekshirib ko'r

Loan klassi tayyor bo'lguncha vaqtincha soxta klass yoz:

```python
class FakeLoan:
    def __init__(self, loan_id, member_id, days):
        self.loan_id, self.member_id, self._d = loan_id, member_id, days
    def days_overdue(self, today=None): return self._d
    def is_returned(self): return False

print(calculate_fine(0))    # 0
print(calculate_fine(2))    # 0
print(calculate_fine(5))    # 3000
print(calculate_fine(500))  # 50000
```

## Test

`tests/test_fine.py` fayl och va `pytest` bilan qoidalarning har birini tekshiradigan testlar yoz (kechirim davri chegarasi: 2 va 3 kun, maksimum chegarasi).

## Topshirish

Branchni push qil va `main` ga Pull Request och. PR tavsifida qaysi chegaraviy holatlarni tekshirganingni yoz.
