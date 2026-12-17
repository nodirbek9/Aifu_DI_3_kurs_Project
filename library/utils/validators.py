"""Tekshiruvchi funksiyalar. Mas'ul: Fayzulloh (vazifalar/03_fayzulloh_validators.md)"""

from datetime import datetime

APOSTROPHES = "'‘’`ʻʼ"


def _is_digits(text):
    """Matn faqat 0-9 raqamlaridan iboratmi."""
    return text.isascii() and text.isdigit()


def is_non_empty(text):
    """Matn bo'sh yoki faqat probeldan iborat bo'lmasa True."""
    return isinstance(text, str) and bool(text.strip())


def is_valid_name(name):
    """Kamida 2 ta harf; faqat harf, probel va apostrof bo'lishi mumkin."""
    if not isinstance(name, str):
        return False
    letters = 0
    for char in name:
        # "ʻ" va "ʼ" isalpha() da harf hisoblanadi, shuning uchun avval tekshiriladi
        if char in APOSTROPHES or char == " ":
            continue
        if not char.isalpha():
            return False
        letters += 1
    return letters >= 2


def is_valid_year(year):
    """Butun son va 1000 dan joriy yilgacha bo'lsa True."""
    # bool ham int hisoblanadi, uni alohida rad etamiz
    if not isinstance(year, int) or isinstance(year, bool):
        return False
    return 1000 <= year <= datetime.now().year


def is_valid_isbn(isbn):
    """Chiziqchalarsiz 10 yoki 13 ta raqam bo'lsa True."""
    if not isinstance(isbn, str):
        return False
    digits = isbn.replace("-", "")
    return len(digits) in (10, 13) and _is_digits(digits)


def is_valid_phone(phone):
    """+998 va undan keyin 9 ta raqam (probel va qavslar e'tiborga olinmaydi)."""
    if not isinstance(phone, str):
        return False
    # Vazifadagi misolda chiziqcha ham bor, shuning uchun u ham olib tashlanadi
    for char in " ()-":
        phone = phone.replace(char, "")
    number = phone[4:]
    return phone.startswith("+998") and len(number) == 9 and _is_digits(number)


def is_valid_email(email):
    """Bitta @, ikkala tomon bo'sh emas, domenda kamida bitta nuqta."""
    if not isinstance(email, str) or email.count("@") != 1:
        return False
    if any(char.isspace() for char in email):
        return False
    local, domain = email.split("@")
    # domain.split(".") bo'sh qism bersa: "mail.", ".uz", "a..uz" kabi xato
    return bool(local) and "." in domain and all(domain.split("."))
