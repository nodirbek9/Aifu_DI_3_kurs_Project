"""Jarima hisoblash. Mas'ul: Adhambek (vazifalar/15_adhambek_fine.md)"""

FINE_PER_DAY = 1000  # so'm
GRACE_PERIOD_DAYS = 2
MAX_FINE = 50000


def calculate_fine(days_overdue):
    """Kechikkan kunlar soniga qarab jarima summasini (so'mda) hisoblaydi."""
    if isinstance(days_overdue, bool) or not isinstance(days_overdue, int):
        raise ValueError("days_overdue butun son (int) bo'lishi kerak.")
    if days_overdue < 0:
        raise ValueError("days_overdue manfiy bo'lishi mumkin emas.")

    if days_overdue <= GRACE_PERIOD_DAYS:
        return 0

    billable_days = days_overdue - GRACE_PERIOD_DAYS
    fine = billable_days * FINE_PER_DAY
    return min(fine, MAX_FINE)


def fine_for_loan(loan, today=None):
    """Bitta Loan obyekti uchun kechikish jarimasini hisoblaydi."""
    days = loan.days_overdue(today)
    return calculate_fine(days)


def total_fines(loans, today=None):
    """Faqat qaytarilmagan ijaralar bo'yicha umumiy jarima yig'indisini qaytaradi."""
    return sum(
        fine_for_loan(loan, today)
        for loan in loans
        if not loan.is_returned()
    )


def member_fines(loans, member_id, today=None):
    """Ma'lum bir a'zoning faqat qaytarilmagan ijaralari bo'yicha jami jarimasini hisoblaydi."""
    return sum(
        fine_for_loan(loan, today)
        for loan in loans
        if loan.member_id == member_id and not loan.is_returned()
    )


def has_unpaid_fines(loans, member_id, today=None):
    """A'zoning qaytarilmagan va jarima hisoblanadigan kechikkan kitobi borligini tekshiradi."""
    for loan in loans:
        if loan.member_id == member_id and not loan.is_returned():
            if fine_for_loan(loan, today) > 0:
                return True
    return False


def fine_report(loans, today=None):
    """Faqat qaytarilmagan va kechikkan ijaralar hisobotini (loan_id, member_id, days, fine) kamayish tartibida qaytaradi."""
    report = []
    for loan in loans:
        if loan.is_returned():
            continue
        days = loan.days_overdue(today)
        fine = calculate_fine(days)
        if fine > 0:
            report.append((loan.loan_id, loan.member_id, days, fine))

    report.sort(key=lambda item: item[3], reverse=True)
    return report
