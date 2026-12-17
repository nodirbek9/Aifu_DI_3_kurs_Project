
"""
Library Management System
=========================
File: library/utils/menu.py
Purpose: Safe input and menu utilities.

Author: Yigitaliyev In'omjon
Branch: feature/inomjon-menu
"""

import os
import platform
from typing import Optional, Sequence


# ============================================================
# CONSTANTS
# ============================================================

EXIT_OPTION = "Chiqish"
PAUSE_MESSAGE = "Davom etish uchun Enter bosing..."
CANCEL_MESSAGE = "\n[!] Amal bekor qilindi."


# ============================================================
# MENU FUNCTIONS
# ============================================================

def show_menu(title: str, options: Sequence[str]) -> None:
    """Sarlavha va raqamlangan menyu variantlarini chiqaradi."""

    print(f"\n=== {title} ===")

    for index, option in enumerate(options, start=1):
        print(f"{index}. {option}")

    print(f"0. {EXIT_OPTION}")


def ask_int(
    prompt: str,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None
) -> Optional[int]:
    """
    Xavfsiz butun son qabul qiladi.

    Noto'g'ri qiymat kiritilsa qayta so'raydi.
    Ctrl+C yoki Ctrl+D bosilsa None qaytaradi.
    """

    while True:
        try:
            raw_value = input(prompt).strip()

            if not raw_value:
                print("[!] Qiymat bo'sh bo'lmasligi kerak.")
                continue

            value = int(raw_value)

            if min_value is not None and value < min_value:
                print(f"[!] Qiymat kamida {min_value} bo'lishi kerak.")
                continue

            if max_value is not None and value > max_value:
                print(f"[!] Qiymat ko'pi bilan {max_value} bo'lishi kerak.")
                continue

            return value

        except ValueError:
            print("[!] Xato! Iltimos, butun son kiriting.")

        except (KeyboardInterrupt, EOFError):
            print(CANCEL_MESSAGE)
            return None


def ask_text(
    prompt: str,
    allow_empty: bool = False
) -> Optional[str]:
    """
    Xavfsiz matn qabul qiladi.

    allow_empty=False bo'lsa bo'sh matn qabul qilinmaydi.
    Natija strip() qilinib qaytariladi.
    """

    while True:
        try:
            value = input(prompt).strip()

            if not value and not allow_empty:
                print("[!] Matn bo'sh bo'lmasligi kerak.")
                continue

            return value

        except (KeyboardInterrupt, EOFError):
            print(CANCEL_MESSAGE)
            return None


def ask_yes_no(prompt: str) -> Optional[bool]:
    """
    Ha/yo'q javobini qabul qiladi.

    Ha: True
    Yo'q: False
    Bekor qilindi: None
    """

    yes_answers = {"ha", "h", "yes", "y"}
    no_answers = {"yo'q", "yoq", "yo‘q", "n", "no"}

    while True:
        try:
            answer = input(
                f"{prompt} (ha/yo'q): "
            ).strip().lower()

            if answer in yes_answers:
                return True

            if answer in no_answers:
                return False

            print("[!] Iltimos, ha yoki yo'q deb javob bering.")

        except (KeyboardInterrupt, EOFError):
            print(CANCEL_MESSAGE)
            return None


def choose_menu(
    title: str,
    options: Sequence[str]
) -> Optional[int]:
    """
    Menyuni chiqaradi va tanlangan raqamni qaytaradi.

    0 - Chiqish.
    1...N - Tanlangan variant.
    None - Bekor qilindi.
    """

    show_menu(title, options)

    return ask_int(
        "\nTanlovingizni kiriting: ",
        min_value=0,
        max_value=len(options)
    )


# ============================================================
# TERMINAL FUNCTIONS
# ============================================================

def pause() -> None:
    """Foydalanuvchi Enter bosishini kutadi."""

    try:
        input(f"\n{PAUSE_MESSAGE}")
    except (KeyboardInterrupt, EOFError):
        print(CANCEL_MESSAGE)


def clear_screen() -> None:
    """Windows, Linux va Mac terminal ekranini tozalaydi."""

    command = "cls" if platform.system() == "Windows" else "clear"
    os.system(command)


# ============================================================
# MANUAL TESTING
# ============================================================

def run_tests() -> None:
    """Barcha funksiyalarni mustaqil sinab ko'rish."""

    options = [
        "Menyuni sinash",
        "Butun son kiritish",
        "Matn kiritish",
        "Ixtiyoriy matn kiritish",
        "Ha/yo'q funksiyasi",
        "Pause funksiyasi",
        "Ekranni tozalash"
    ]

    while True:
        choice = choose_menu("MENU FUNKSIYALARI TESTI", options)

        if choice is None or choice == 0:
            print("\nTest yakunlandi. Xayr!")
            break

        elif choice == 1:
            show_menu(
                "KUTUBXONA",
                ["Kitob qo'shish", "Kitoblar ro'yxati"]
            )

        elif choice == 2:
            result = ask_int(
                "Butun son kiriting: ",
                min_value=1,
                max_value=100
            )
            print("Natija:", result)

        elif choice == 3:
            result = ask_text("Ismingizni kiriting: ")
            print("Natija:", result)

        elif choice == 4:
            result = ask_text(
                "Izoh kiriting: ",
                allow_empty=True
            )
            print("Natija:", repr(result))

        elif choice == 5:
            result = ask_yes_no("Davom etamizmi?")
            print("Natija:", result)

        elif choice == 6:
            pause()

        elif choice == 7:
            clear_screen()
            print("Ekran tozalandi.")

        pause()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    run_tests()
