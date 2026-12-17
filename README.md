# Kutubxona boshqaruvi

3-kurs guruhi uchun jamoaviy loyiha. Kutubxona uchun kitoblar, a'zolar va kitob berish/qaytarishni boshqaradigan dastur yozamiz. Avval konsolda ishlaydi, keyin Flask bilan web ko'rinishi qo'shiladi.

Har bir talabaning o'z fayli bor. Vazifangizni `vazifalar/` papkasidan toping (fayl nomida ismingiz bor).

## Papkalar

```
library/
  models/      Book, Member, Loan
  utils/       tekshirish, chiroyli chiqarish, menyu, xatolar, logger
  services/    kitob, a'zo, qidiruv, saralash, statistika, tarix, jarima, ijara
  storage/     JSON va SQLite'da saqlash
  web/         Flask
  core.py      hammasini bog'laydigan Library klassi
main.py        konsol dastur
tests/         pytest testlar
vazifalar/     sizning vazifangiz
```

## Ishlash tartibi

1. Repo'ni clone qiling: `git clone https://github.com/nodirbek9/Aifu_DI_3_kurs_Project.git`
2. `pip install -r requirements.txt`
3. O'z branchingizni oching: `git checkout -b feature/ismingiz-modul` (masalan `feature/oybek-book`)
4. Faqat O'ZINGIZNING faylingizni o'zgartiring. Boshqaning fayliga tegmang.
5. Tez-tez `git pull origin main` qilib turing, chunki boshqalar ham ish topshiradi.
6. Tayyor bo'lgach push qiling va GitHub'da Pull Request oching (`main` ga).
7. Men ko'rib chiqaman. Izoh yozsam tuzatib, o'sha branchga yana push qilasiz.

`main` ga to'g'ridan-to'g'ri push qilmang.

## Kod yozish qoidalari

- Nomlar inglizcha (`get_book`, `member_id`), izohlar o'zbekcha bo'lishi mumkin.
- Funksiya va klasslarga qisqa docstring yozing.
- Vazifa faylidagi nomlar va parametrlarni o'zgartirmang. Boshqalar sizning kodingizni shu nom bilan chaqiradi.
- Kodni o'zingiz tushunib yozing. Savol so'rashdan uyalmang, lekin boshqadan ko'chirmang.
