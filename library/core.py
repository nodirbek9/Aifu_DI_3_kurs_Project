"""Hamma servislarni bir joyga yig'adigan Library klassi.
Mas'ul: Ilxom (vazifalar/19_ilxom_core_cli_tests.md)

Web va CLI ikkalasi ham shu klassdan foydalanadi, shuning uchun ichki tuzilishi
quyidagicha bo'lishi SHART:

    lib = Library(storage=None)   # storage berilmasa JsonStorage("data")
    lib.books      -> BookService
    lib.members    -> MemberService
    lib.loans      -> LoanService
    lib.history    -> History
"""
