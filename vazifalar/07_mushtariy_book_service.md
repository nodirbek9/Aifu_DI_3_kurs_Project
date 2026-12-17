# Vazifa: kitoblar servisi

Talaba: Axmedova Mushtariy
Fayl: `library/services/book_service.py`
Branch: `feature/mushtariy-book-service`

Book klassi faqat bitta kitobni biladi. Hamma kitoblarni boshqaradigan, qo'shadigan, o'chiradigan klass esa BookService. Sen shuni yozasan.

## Nima yozasan

```python
class BookService:
    def __init__(self, storage): ...
```

`storage` bu `library/storage/base.py` dagi `Storage` interfeysi (`load(collection)` va `save(collection, items)`). Sen u qanday saqlashini bilishing shart emas.

`__init__` ichida `storage.load("books")` dan dict'lar ro'yxatini ol, har birini `Book.from_dict()` bilan Book'ga aylantir va ichki `dict`da ISBN bo'yicha saqla (`self._books = {isbn: Book}`).

Metodlar:

- `add_book(book)` - qo'shadi va saqlaydi. Shu ISBN bor bo'lsa `DuplicateError`. ISBN, nom, muallif va yilni `validators.py` dagi funksiyalar bilan tekshir, noto'g'ri bo'lsa `ValidationError` ko'tar.
- `get_book(isbn)` - kitobni qaytaradi, yo'q bo'lsa `BookNotFoundError`.
- `remove_book(isbn)` - o'chiradi va saqlaydi. Kitobning hamma nusxasi javonda bo'lmasa (`available != copies`) o'chirishga ruxsat berma, `LoanError` ko'tar.
- `list_books()` - hamma kitoblar ro'yxati (`list`).
- `add_copies(isbn, count)` - nusxa sonini oshiradi (`copies` va `available` ikkalasi).
- `save()` - hozirgi holatni `storage.save("books", [...])` bilan yozadi. Boshqa servislar (masalan ijara) kitob holatini o'zgartirgach shuni chaqiradi, shuning uchun nomi aynan `save` bo'lsin.

## Qoidalar

- Xatolar `library/utils/exceptions.py` da.
- Tekshiruv funksiyalari Fayzulloh yozyapti. Tayyor bo'lguncha o'zing vaqtincha tekshirib tur, keyin ularni ulaysan.
- Storage uchun test qilishda oddiy soxta klass yoz:

```python
class FakeStorage:
    def __init__(self): self.data = {}
    def load(self, name): return self.data.get(name, [])
    def save(self, name, items): self.data[name] = items
```

## Topshirish

Branchni push qil va `main` ga Pull Request och.
