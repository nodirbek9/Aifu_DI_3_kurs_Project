# Vazifa: menyu va input funksiyalari

Talaba: Yigitaliyev In'omjon
Fayl: `library/utils/menu.py`
Branch: `feature/inomjon-menu`

Konsol dasturda foydalanuvchidan har doim biror narsa so'raymiz. Agar foydalanuvchi son o'rniga harf yozsa dastur yiqilib qolmasligi kerak. Shu uchun "xavfsiz input" funksiyalarini sen yozasan. Keyin Ilxom ularni `main.py` da ishlatadi.

## Nima yozasan

- `show_menu(title, options)` - sarlavha va raqamlangan variantlarni chiqaradi. Oxirida `0. Chiqish` o'zi qo'shilsin.

  ```
  === Kutubxona ===
  1. Kitob qo'shish
  2. Kitoblar ro'yxati
  0. Chiqish
  ```

- `ask_int(prompt, min_value=None, max_value=None)` - butun son so'raydi. Noto'g'ri yozilsa yoki oraliqdan tashqarida bo'lsa tushuntirib, qayta so'raydi. To'g'ri son kelguncha to'xtamaydi.
- `ask_text(prompt, allow_empty=False)` - matn so'raydi. Bo'sh qoldirsa (va `allow_empty=False` bo'lsa) qayta so'raydi. Natijani `strip()` qilib qaytar.
- `ask_yes_no(prompt)` - `ha/yo'q` (yoki `h/y`, `y/n`) so'raydi, `True`/`False` qaytaradi. Boshqa narsa yozsa qayta so'raydi.
- `choose_menu(title, options)` - `show_menu` ni chiqaradi, `ask_int` bilan tanlovni oladi va tanlangan raqamni qaytaradi (0 = chiqish).
- `pause()` - "Davom etish uchun Enter bosing..." deb kutadi.
- `clear_screen()` - ekranni tozalaydi (`os.system` ishlatsa bo'ladi, Windows va Mac farqiga e'tibor ber).

## Qoidalar

- `Ctrl+C` yoki `Ctrl+D` bosilganda dastur xunuk traceback bilan chiqmasin. `KeyboardInterrupt` va `EOFError` ni ushla va `ask_*` funksiyalarida `None` qaytar yoki "Bekor qilindi" deb chiq.
- `input()` ni faqat shu faylda ishlat. Boshqa modullar to'g'ridan-to'g'ri `input()` chaqirmasligi kerak.

## O'zing tekshirib ko'r

Faylning pastiga `if __name__ == "__main__":` bloki yoz va hamma funksiyani qo'lda sinab ko'r. Harf kiritib, bo'sh qoldirib, juda katta son yozib ham sina.

## Topshirish

Branchni push qil va `main` ga Pull Request och.
