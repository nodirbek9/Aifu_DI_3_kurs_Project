# Vazifa: kitob berish va qaytarib olish

Talaba: Ruzimurotov Shamshod
Fayl: `library/services/loan_service.py`
Branch: `feature/shamshod-loan-service`

Bu loyihaning asosiy qismi: kimdir kitob olmoqchi bo'lsa tekshiruvlarni o'tkazib, kitobni beradi, qaytarsa qabul qiladi. Sen boshqalar yozgan qismlarni bir-biriga ulaysan, shuning uchun avval ularning vazifa fayllarini (`vazifalar/` papkasi) o'qib chiq: Book (01), Member (02), BookService (07), MemberService (09), History (13), Loan (14), Fine (15).

## Nima yozasan

```python
class LoanService:
    def __init__(self, storage, book_service, member_service, history=None, today_func=None): ...
```

- `storage` dan `"loans"` collection'ini yuklab `Loan.from_dict()` bilan Loan'larga aylantirasan.
- `history` berilgan bo'lsa har bir amalni unga yozasan (`history.add_record(...)`).
- `today_func` berilmasa bugungi sana (`date.today`). Testda soxta sanani berish uchun kerak.

Metodlar:

- `borrow_book(isbn, member_id)` - kitob berish. Tartib:
  1. A'zo va kitobni servislardan ol (topilmasa servislarning o'zi xato ko'taradi).
  2. A'zo `can_borrow()` bo'lishi kerak, aks holda `LoanError("limit")`.
  3. A'zoning kechikkan kitobi bo'lsa bermaysan (`LoanError`). Adhambek yozgan `fine.has_unpaid_fines` dan foydalan.
  4. Kitob mavjud (`available > 0`) bo'lishi kerak, aks holda `BookNotAvailableError`.
  5. `book.borrow()`, `member.add_book(isbn)`, yangi `Loan` yarat (ID = oxirgi + 1).
  6. Hammasini saqla: `book_service.save()`, `member_service.save()`, o'zingning loans.
  7. Tarixga `"borrow"` yoz va yaratilgan Loan'ni qaytar.
- `return_book(loan_id)` - qaytarish. Loan'ni top (topilmasa `LoanError`), `loan.close()`, `book.give_back()`, `member.remove_book(isbn)`, saqlash, tarix. Qaytarish natijasi sifatida `(loan, fine)` kortej qaytar (`fine` bu jarima summasi).
- `active_loans()` - qaytarilmaganlar.
- `member_loans(member_id, only_active=True)` - bitta a'zoning ijaralari.
- `overdue_loans()` - kechikkanlar.
- `get_loan(loan_id)` - bitta ijara.

## Muhim

Bir amal o'rtasida xato chiqsa ma'lumot yarim o'zgargan holda qolmasligi kerak. Masalan `book.borrow()` o'tib, `member.add_book()` xato bersa kitobning `available` soni noto'g'ri qolib ketadi. Buni qanday hal qilishni o'zing o'ylab ko'r (tekshiruvlarni o'zgartirishdan OLDIN qilish, yoki xato bo'lsa orqaga qaytarish). PR tavsifida qaysi usulni tanlaganingni yoz.

## Test

Hamma narsa (Book, Member va hokazo) tayyor bo'lmasa ham o'z kodingni soxta obyektlar bilan test qilishing mumkin. `tests/test_loan_service.py` ga pytest bilan kamida 6 ta test yoz: muvaffaqiyatli berish, limit, kitob tugagan, kechikkani bor a'zo, qaytarish, jarima bilan qaytarish.

## Topshirish

Branchni push qil va `main` ga Pull Request och. Boshqalarning kodi hali merge bo'lmagan bo'lsa ham o'z qismingni oldindan yozib tur, merge bo'lgach ularga ulaysan.
