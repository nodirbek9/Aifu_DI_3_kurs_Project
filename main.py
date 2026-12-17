"""Kutubxona boshqaruvi uchun konsol (CLI) dasturi.
Mas'ul: Ilxom (vazifalar/19_ilxom_core_cli_tests.md)
"""

import logging

from library.core import Library
from library.models.book import Book
from library.utils.exceptions import LibraryError

MENU_OPTIONS = [
    "Kitob qo'shish",
    "Kitoblar ro'yxati",
    "Kitob qidirish",
    "A'zo qo'shish",
    "A'zolar ro'yxati",
    "Kitob berish",
    "Kitob qaytarish",
    "Kechikkanlar va jarimalar",
    "Statistika",
]

SORT_OPTIONS = [
    ("Nomi bo'yicha", "title"),
    ("Muallif bo'yicha", "author"),
    ("Yil bo'yicha", "year"),
    ("Mavjud nusxa bo'yicha", "available"),
]


def _log_unexpected_error(error):
    """Kutilmagan xatoni loyiha logger'i orqali faylga yozadi."""
    try:
        from library.utils.logger import log_error

        log_error(error)
    except (ImportError, AttributeError):
        logging.getLogger("library").exception("Kutilmagan xatolik: %s", error)


def handle_add_book(lib):
    """Foydalanuvchidan ma'lumot olib kutubxonaga yangi kitob qo'shadi."""
    from library.utils import formatters, menu

    isbn = menu.ask_text("ISBN: ")
    if isbn is None:
        return
    title = menu.ask_text("Kitob nomi: ")
    if title is None:
        return
    author = menu.ask_text("Muallif: ")
    if author is None:
        return
    year = menu.ask_int("Nashr yili: ", min_value=1)
    if year is None:
        return
    copies = menu.ask_int("Nusxalar soni: ", min_value=1)
    if copies is None:
        return

    book = Book(isbn, title, author, year, copies=copies)
    lib.books.add_book(book)
    print(f"Kitob qo'shildi: {formatters.format_book(book)}")


def handle_list_books(lib):
    """Kitoblar ro'yxatini tanlangan saralash tartibida chiqaradi."""
    from library.services import sorting
    from library.utils import formatters, menu

    books = lib.books.list_books()
    if not books:
        print(formatters.books_table(books))
        return

    sort_choice = menu.choose_menu(
        "Saralash turi",
        [label for label, _ in SORT_OPTIONS],
    )
    if sort_choice in (None, 0):
        print(formatters.books_table(books))
        return

    _, sort_key = SORT_OPTIONS[sort_choice - 1]
    reverse = menu.ask_yes_no("Kamayish tartibida saralansinmi?")
    if reverse is None:
        return

    sorted_books = sorting.sort_books(books, key=sort_key, reverse=reverse)
    print(formatters.books_table(sorted_books))


def handle_search_books(lib):
    """Kitoblarni nomi, muallifi yoki ISBN bo'yicha qidiradi."""
    from library.services import search
    from library.utils import formatters, menu

    query = menu.ask_text("Qidiruv (nom, muallif yoki ISBN): ", allow_empty=True)
    if query is None:
        return

    results = search.search(lib.books.list_books(), query)
    print(formatters.books_table(results))


def handle_add_member(lib):
    """Yangi kutubxona a'zosini ro'yxatdan o'tkazadi."""
    from library.utils import formatters, menu

    full_name = menu.ask_text("F.I.Sh.: ")
    if full_name is None:
        return
    phone = menu.ask_text("Telefon (+998...): ")
    if phone is None:
        return
    email = menu.ask_text("Email: ")
    if email is None:
        return

    member = lib.members.add_member(full_name, phone, email)
    print(f"A'zo qo'shildi: {formatters.format_member(member)}")


def handle_list_members(lib):
    """Barcha a'zolar ro'yxatini jadval ko'rinishida chiqaradi."""
    from library.utils import formatters

    members = lib.members.list_members()
    print(formatters.members_table(members))


def handle_borrow_book(lib):
    """A'zoga kitob berish amalini bajaradi."""
    from library.utils import formatters, menu

    isbn = menu.ask_text("Kitob ISBN: ")
    if isbn is None:
        return
    member_id = menu.ask_int("A'zo ID: ", min_value=1)
    if member_id is None:
        return

    loan = lib.loans.borrow_book(isbn, member_id)
    due_text = formatters.format_date(loan.due_date)
    print(f"Kitob berildi! Ijara #{loan.loan_id}, qaytarish muddati: {due_text}")


def handle_return_book(lib):
    """Berilgan kitobni qaytarib oladi va jarimani ko'rsatadi."""
    from library.utils import formatters, menu

    active = lib.loans.active_loans()
    if not active:
        print("Hozirda qaytarilmagan ijaralar yo'q.")
        return

    print("Faol ijaralar:")
    for loan in active:
        print(f"  - {loan}")

    loan_id = menu.ask_int("Qaytariladigan ijara ID: ", min_value=1)
    if loan_id is None:
        return

    confirmed = menu.ask_yes_no(f"Ijara #{loan_id} qaytarilishini tasdiqlaysizmi?")
    if not confirmed:
        print("Amal bekor qilindi.")
        return

    loan, fine_amount = lib.loans.return_book(loan_id)
    print(f"Ijara #{loan.loan_id} muvaffaqiyatli qaytarildi.")
    if fine_amount > 0:
        print(f"Hisoblangan jarima: {formatters.money(fine_amount)}")
    else:
        print("Jarima yo'q.")


def handle_overdue_and_fines(lib):
    """Kechikkan ijaralar va jarimalar hisobotini chiqaradi."""
    from library.services import fine
    from library.utils import formatters

    overdue = lib.loans.overdue_loans()
    if not overdue:
        print("Kechikkan ijaralar yo'q.")
        return

    today_func = getattr(lib.loans, "_today", None)
    today = today_func() if callable(today_func) else None

    report = fine.fine_report(overdue, today=today)
    print("Kechikkan ijaralar va jarimalar:")
    if report:
        for loan_id, member_id, days, amount in report:
            print(
                f"  Ijara #{loan_id} | A'zo #{member_id} | "
                f"{days} kun kechikkan | Jarima: {formatters.money(amount)}"
            )
    else:
        for loan in overdue:
            days = loan.days_overdue(today)
            print(
                f"  Ijara #{loan.loan_id} | A'zo #{loan.member_id} | "
                f"{days} kun kechikkan | Jarima: {formatters.money(0)} (kechirim davri)"
            )

    total = fine.total_fines(overdue, today=today)
    print(f"Jami jarima: {formatters.money(total)}")


def handle_stats(lib):
    """Kutubxona statistikasini chiqaradi."""
    info = lib.summary()
    top_author = info.get("top_author") or "-"
    print("=== Kutubxona statistikasi ===")
    print(f"Kitob nomlari:    {info.get('titles', 0)}")
    print(f"Jami nusxalar:    {info.get('copies', 0)}")
    print(f"Mavjud nusxalar:  {info.get('available', 0)}")
    print(f"Berilgan nusxalar:{info.get('borrowed', 0)}")
    print(f"Eng ko'p muallif: {top_author}")
    print(f"A'zolar soni:     {info.get('members', 0)}")
    print(f"Faol ijaralar:    {info.get('active_loans', 0)}")
    print(f"Kechikkanlar:     {info.get('overdue_loans', 0)}")


HANDLERS = {
    1: handle_add_book,
    2: handle_list_books,
    3: handle_search_books,
    4: handle_add_member,
    5: handle_list_members,
    6: handle_borrow_book,
    7: handle_return_book,
    8: handle_overdue_and_fines,
    9: handle_stats,
}


def run(lib=None):
    """Asosiy menyu siklini ishga tushiradi."""
    from library.utils import menu

    if lib is None:
        lib = Library()

    while True:
        try:
            choice = menu.choose_menu("Kutubxona boshqaruvi", MENU_OPTIONS)
        except (KeyboardInterrupt, EOFError):
            print("\nDastur yakunlandi.")
            break

        if choice in (None, 0):
            print("Xayr!")
            break

        handler = HANDLERS.get(choice)
        if handler is None:
            print("Noto'g'ri tanlov.")
            continue

        try:
            handler(lib)
        except LibraryError as exc:
            print(f"Xatolik: {exc}")
        except ValueError as exc:
            print(f"Noto'g'ri ma'lumot: {exc}")
        except Exception as exc:
            _log_unexpected_error(exc)
            print("Kutilmagan xatolik yuz berdi. Tafsilotlar log fayliga yozildi.")


if __name__ == "__main__":
    run()
