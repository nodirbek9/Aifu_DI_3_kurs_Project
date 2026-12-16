# Vazifalar ro'yxati

Daraja 1 - eng past, 5 - eng yuqori. Tartib raqami fayl nomi bilan bir xil.

| № | Talaba | Daraja | Fayl | Vazifa |
|---|--------|--------|------|--------|
| 1 | Ergashaliyev Oybek | 1 | models/book.py | Book klassi |
| 2 | Nishonboyeva Buroxila | 1 | models/member.py | Member klassi |
| 3 | Raufjonov Fayzulloh | 1 | utils/validators.py | tekshiruv funksiyalari |
| 4 | Xamidullayev Sunnatilla | 1 | utils/formatters.py | chiroyli chiqarish |
| 5 | Yigitaliyev In'omjon | 1 | utils/menu.py | menyu va input |
| 6 | Abdujalilov Jasurbek | 2 | services/search.py | qidiruv |
| 7 | Axmedova Mushtariy | 2 | services/book_service.py | kitoblar servisi |
| 8 | Yusupov Umidjon | 2 | utils/exceptions.py, logger.py | xatolar va logger |
| 9 | Abdumajidova Madinabonu | 2 | services/member_service.py | a'zolar servisi |
| 10 | G'aybullayeva Risolat | 2 | services/stats.py | statistika |
| 11 | Komiljonov Abdulaziz | 2 | storage/json_storage.py | JSON saqlash |
| 12 | Qo'ldashev Bohodirjon | 2 | services/sorting.py | saralash |
| 13 | Turdiqulov Jasurbek | 2 | services/history.py | amallar tarixi |
| 14 | Nabixo'jayeva Nigora | 3 | models/loan.py | Loan klassi |
| 15 | Po'latov Adhambek | 3 | services/fine.py | jarima |
| 16 | Ruzimurotov Shamshod | 3 | services/loan_service.py | kitob berish/qaytarish |
| 17 | Gafurov Mahmud | 4 | storage/sqlite_storage.py | SQLite |
| 18 | G'ulomov Izatillo | 5 | web/app.py | Flask web |
| 19 | Qodirov Ilxom | 5 | core.py, main.py, tests | integratsiya, CLI, testlar |

Kim kimning kodiga tayanadi:

- Book, Member, Loan, exceptions, validators hammaga kerak, shuning uchun 1-daraja talabalari birinchi bo'lib topshirishi kerak.
- services storage'ni `library/storage/base.py` dagi interfeys orqali ishlatadi.
- core.py va web oxirida hamma narsa merge bo'lgach ishga tushadi, lekin ular kodni oldindan yozib qo'yishi mumkin.
