# Vazifa: tekshiruv funksiyalari

Talaba: Raufjonov Fayzulloh
Fayl: `library/utils/validators.py`
Branch: `feature/fayzulloh-validators`

Dasturga foydalanuvchi turli narsa kiritadi: noto'g'ri telefon, bo'sh ism, 3000-yil... Shularni ushlaydigan kichik funksiyalar kerak. Hammasi oddiy funksiya, klass shart emas. Har biri `True` yoki `False` qaytaradi.

## Nima yozasan

- `is_non_empty(text)` - matn bo'sh yoki faqat probeldan iborat bo'lmasa `True`.
- `is_valid_name(name)` - kamida 2 ta harf bo'lsin, ichida raqam bo'lmasin. Apostrof (`'`, `‘`, `` ` ``) va probel bo'lishi mumkin: `"G'ulom Aliyev"` to'g'ri.
- `is_valid_year(year)` - butun son va 1000 dan joriy yilgacha oraliqda. Joriy yilni `datetime` dan ol, qo'lda yozib qo'yma.
- `is_valid_isbn(isbn)` - chiziqchalarni (`-`) olib tashlagandan keyin 10 yoki 13 ta raqam bo'lsa `True`. Masalan `"978-0-13-235088-4"` to'g'ri.
- `is_valid_phone(phone)` - O'zbekiston formati: `+998` va undan keyin 9 ta raqam. Probel va qavslar bo'lsa ularni olib tashlab tekshir.
- `is_valid_email(email)` - ichida bitta `@` bo'lsin, `@` dan keyin kamida bitta nuqta bo'lsin, ikkala tomon bo'sh bo'lmasin. `re` ishlatsang bo'ladi, ishlatmasang ham bo'ladi.

## Qoidalar

- Funksiyalar hech qachon xato ko'tarmasin. Noto'g'ri tur (masalan `None` yoki son) kelsa ham `False` qaytarsin.
- Har bir funksiyaga kamida 3 ta to'g'ri va 3 ta noto'g'ri misol bilan o'zing sinab ko'r.

## O'zing tekshirib ko'r

```python
from library.utils.validators import *

print(is_valid_isbn("978-0-13-235088-4"))   # True
print(is_valid_isbn("12345"))               # False
print(is_valid_phone("+998 (90) 123-45-67"))  # True
print(is_valid_email("ali@mail"))           # False
print(is_valid_year("2020"))                # False (matn)
```

## Ixtiyoriy

Vaqting qolsa `tests/test_validators.py` fayl och va yuqoridagi misollarni `assert` bilan yoz.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
