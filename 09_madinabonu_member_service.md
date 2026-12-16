# Vazifa: a'zolar servisi

Talaba: Abdumajidova Madinabonu
Fayl: `library/services/member_service.py`
Branch: `feature/madinabonu-member-service`

Mushtariy kitoblar servisini yozyapti, sen esa a'zolar uchun xuddi shunga o'xshash servis yozasan. Ikkalasi bir xil usulda ishlaydi, shuning uchun uning fayliga qarab o'xshatib yozsang bo'ladi. Farqi: a'zoning ID'sini odam kiritmaydi, servisning o'zi beradi.

## Nima yozasan

```python
class MemberService:
    def __init__(self, storage): ...
```

`__init__` da `storage.load("members")` dan ro'yxatni olib, `Member.from_dict()` bilan Member'larga aylantir va ichki dict'da `member_id` bo'yicha saqla.

Metodlar:

- `add_member(full_name, phone, email)` - yangi `Member` yaratadi, ID'sini o'zi beradi (mavjud eng katta ID + 1, hech kim bo'lmasa 1), saqlaydi va yaratilgan Member'ni qaytaradi. Ism, telefon, email'ni `validators.py` dagi funksiyalar bilan tekshir. Xato bo'lsa `ValidationError`. Shu telefon bilan a'zo bor bo'lsa `DuplicateError`.
- `get_member(member_id)` - qaytaradi, yo'q bo'lsa `MemberNotFoundError`.
- `remove_member(member_id)` - o'chiradi. A'zoda qaytarilmagan kitob bo'lsa (`borrowed_isbns` bo'sh emas) o'chirma, `LoanError` ko'tar.
- `list_members()` - hamma a'zolar ro'yxati.
- `find_by_name(text)` - ismida `text` bor a'zolar (katta-kichik harf farqi yo'q).
- `update_contact(member_id, phone=None, email=None)` - faqat berilgan maydonlarni yangilaydi, yangi qiymatni tekshiradi.
- `save()` - hozirgi holatni saqlaydi. Ijara servisi a'zoning kitoblar ro'yxatini o'zgartirgach shuni chaqiradi, nomi aynan `save` bo'lsin.

## Qoidalar

- Xatolar `library/utils/exceptions.py` da.
- O'chirilgan a'zoning ID'si keyingi a'zoga berilmasin deb o'ylasang, "eng katta ID + 1" usuli bunga yetarli emas. Bu holatni qanday hal qilishni o'zing o'ylab ko'r va PR'da yozib qoldir (majburiy emas, oddiy variant ham qabul).
- Test uchun soxta storage:

```python
class FakeStorage:
    def __init__(self): self.data = {}
    def load(self, name): return self.data.get(name, [])
    def save(self, name, items): self.data[name] = items
```

## Topshirish

Branchni push qil va `main` ga Pull Request och.
