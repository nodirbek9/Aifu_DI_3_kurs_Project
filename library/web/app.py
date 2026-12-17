"""Flask web interfeys: kitoblar, a'zolar va ijara uchun sahifalar."""
import os
from dataclasses import asdict, is_dataclass

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from library.models.book import Book
from library.utils.exceptions import LibraryError

BOOK_SORT_FIELDS = ("title", "author", "year", "isbn")


def _to_id(value):
    """Formadan kelgan id ni songa aylantiradi (raqam bo'lsa)."""
    value = str(value).strip()
    return int(value) if value.isdigit() else value


def _value(obj, name, default=None):
    """Atribut yoki metod natijasini qaytaradi (masalan, loan.is_overdue)."""
    value = getattr(obj, name, default)
    return value() if callable(value) else value


def _build_book(form):
    """Formadan Book yaratadi. Book konstruktori boshqacha bo'lsa, shu yerni moslang."""
    return Book(
        isbn=form.get("isbn", "").strip(),
        title=form.get("title", "").strip(),
        author=form.get("author", "").strip(),
        year=int(form.get("year", "").strip()),
    )


def _book_to_dict(book):
    return asdict(book) if is_dataclass(book) else dict(vars(book))


def create_app(library=None):
    """Flask ilovasini yaratadi. `library` berilmasa, haqiqiy Library() ishlatiladi."""
    if library is None:
        from library.core import Library

        library = Library()
    lib = library

    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

    def active_loans(member_id=None):
        items = []
        for loan in lib.loans.active_loans():
            if member_id is not None and str(loan.member_id) != str(member_id):
                continue
            items.append({"loan": loan, "overdue": bool(_value(loan, "is_overdue", False))})
        return items

    @app.route("/")
    def index():
        loans = active_loans()
        return render_template(
            "index.html",
            books_count=len(lib.books.list_books()),
            members_count=len(lib.members.list_members()),
            loans=loans,
            overdue_count=sum(1 for item in loans if item["overdue"]),
        )

    @app.route("/books")
    def books():
        query = request.args.get("q", "").strip().lower()
        sort = request.args.get("sort", "")
        items = list(lib.books.list_books())
        if query:
            items = [
                b for b in items
                if query in f"{b.isbn} {b.title} {b.author}".lower()
            ]
        if sort in BOOK_SORT_FIELDS:
            items.sort(key=lambda b: str(getattr(b, sort, "")).lower())
        return render_template("books.html", books=items, q=query, sort=sort,
                               sort_fields=BOOK_SORT_FIELDS)

    @app.route("/books/add", methods=["GET", "POST"])
    def book_add():
        if request.method == "POST":
            try:
                lib.books.add_book(_build_book(request.form))
            except (LibraryError, ValueError) as error:
                flash(str(error) or "Ma'lumot noto'g'ri kiritildi", "error")
                return render_template("book_add.html", form=request.form), 400
            flash("Kitob qo'shildi", "success")
            return redirect(url_for("books"))
        return render_template("book_add.html", form={})

    @app.route("/books/<isbn>/delete", methods=["POST"])
    def book_delete(isbn):
        try:
            lib.books.remove_book(isbn)
            flash("Kitob o'chirildi", "success")
        except LibraryError as error:
            flash(str(error), "error")
        return redirect(url_for("books"))

    @app.route("/members", methods=["GET", "POST"])
    def members():
        if request.method == "POST":
            try:
                lib.members.add_member(
                    request.form.get("full_name", "").strip(),
                    request.form.get("phone", "").strip(),
                    request.form.get("email", "").strip(),
                )
            except (LibraryError, ValueError) as error:
                flash(str(error) or "Ma'lumot noto'g'ri kiritildi", "error")
                return render_template(
                    "members.html", members=lib.members.list_members(), form=request.form
                ), 400
            flash("A'zo qo'shildi", "success")
            return redirect(url_for("members"))
        return render_template("members.html", members=lib.members.list_members(), form={})

    @app.route("/members/<member_id>")
    def member_detail(member_id):
        try:
            member = lib.members.get_member(_to_id(member_id))
        except LibraryError as error:
            flash(str(error), "error")
            return redirect(url_for("members"))
        return render_template("member_detail.html", member=member,
                               loans=active_loans(member_id))

    @app.route("/borrow", methods=["GET", "POST"])
    def borrow():
        if request.method == "POST":
            try:
                lib.loans.borrow_book(
                    request.form.get("isbn", "").strip(),
                    _to_id(request.form.get("member_id", "")),
                )
            except (LibraryError, ValueError) as error:
                flash(str(error) or "Ma'lumot noto'g'ri kiritildi", "error")
                return render_template(
                    "borrow.html", books=lib.books.list_books(),
                    members=lib.members.list_members(), form=request.form,
                ), 400
            flash("Kitob berildi", "success")
            return redirect(url_for("index"))
        return render_template("borrow.html", books=lib.books.list_books(),
                               members=lib.members.list_members(), form={})

    @app.route("/return/<loan_id>", methods=["POST"])
    def return_loan(loan_id):
        try:
            _loan, fine = lib.loans.return_book(_to_id(loan_id))
            if fine:
                flash(f"Kitob qaytarildi. Jarima: {fine}", "error")
            else:
                flash("Kitob qaytarildi", "success")
        except LibraryError as error:
            flash(str(error), "error")
        return redirect(url_for("index"))

    @app.route("/api/books")
    def api_books():
        return jsonify([_book_to_dict(b) for b in lib.books.list_books()])

    return app


if __name__ == "__main__":
    create_app().run()