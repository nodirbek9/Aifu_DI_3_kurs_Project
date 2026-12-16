"""Flask web interfeys. Mas'ul: Izatillo (vazifalar/18_izatillo_flask_web.md)"""

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, jsonify
)
from datetime import date, datetime, timedelta
import inspect


# ==============================
# DEMO BACKEND
# ==============================

class LibraryError(Exception):
    pass


class DemoBooks:
    def __init__(self):
        self.data = [
            {
                "isbn": "978-1",
                "title": "O'tkan kunlar",
                "author": "Abdulla Qodiriy",
                "year": 1926,
                "quantity": 5
            },
            {
                "isbn": "978-2",
                "title": "Mehrobdan chayon",
                "author": "Abdulla Qodiriy",
                "year": 1929,
                "quantity": 3
            },
            {
                "isbn": "978-3",
                "title": "Sariq devni minib",
                "author": "Xudoyberdi To'xtaboyev",
                "year": 1968,
                "quantity": 4
            }
        ]

    def list_books(self):
        return self.data

    def get_book(self, isbn):
        for book in self.data:
            if book["isbn"] == isbn:
                return book
        raise LibraryError("Kitob topilmadi!")

    def add_book(self, **kwargs):
        if any(b["isbn"] == kwargs["isbn"] for b in self.data):
            raise LibraryError("Bu ISBN mavjud!")
        self.data.append(kwargs)

    def remove_book(self, isbn):
        book = self.get_book(isbn)
        self.data.remove(book)


class DemoMembers:
    def __init__(self):
        self.data = [
            {"id": 1, "name": "Ali Valiyev", "phone": "+998901112233"},
            {"id": 2, "name": "Vali Aliyev", "phone": "+998902223344"}
        ]

    def list_members(self):
        return self.data

    def get_member(self, member_id):
        for member in self.data:
            if member["id"] == member_id:
                return member
        raise LibraryError("A'zo topilmadi!")

    def add_member(self, **kwargs):
        new_id = max([m["id"] for m in self.data], default=0) + 1
        self.data.append({"id": new_id, **kwargs})


class DemoLoans:
    def __init__(self):
        self.data = []

    def active_loans(self):
        return self.data

    def borrow_book(self, member_id, isbn):
        if any(l["isbn"] == isbn for l in self.data):
            raise LibraryError("Bu kitob hozir boshqa a'zoda!")

        loan = {
            "id": len(self.data) + 1,
            "member_id": int(member_id),
            "isbn": isbn,
            "borrow_date": date.today(),
            "due_date": date.today() + timedelta(days=14)
        }
        self.data.append(loan)

    def return_book(self, loan_id):
        for loan in self.data:
            if loan["id"] == int(loan_id):
                days = (date.today() - loan["due_date"]).days
                fine = max(0, days) * 1000
                self.data.remove(loan)
                return fine
        raise LibraryError("Ijara ma'lumoti topilmadi!")


class DemoLibrary:
    def __init__(self):
        self.books = DemoBooks()
        self.members = DemoMembers()
        self.loans = DemoLoans()
        self.history = None


# ==============================
# YORDAMCHI FUNKSIYALAR
# ==============================

def get_value(obj, *names, default=""):
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return default


def as_dict(obj):
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "__dict__"):
        return vars(obj).copy()
    return {}


def as_list(value):
    if value is None:
        return []
    if isinstance(value, dict):
        return list(value.values())
    return list(value)


def call_service(method, values):
    """Metod parametrlariga mos qiymatlarni uzatadi."""
    signature = inspect.signature(method)
    params = signature.parameters

    if any(p.kind == inspect.Parameter.VAR_KEYWORD
           for p in params.values()):
        return method(**values)

    aliases = {
        "member_id": ["member_id", "id", "member"],
        "isbn": ["isbn", "book_isbn", "book_id"],
        "title": ["title", "name"],
        "author": ["author", "writer"],
        "phone": ["phone", "phone_number"],
        "name": ["name", "full_name"],
        "quantity": ["quantity", "count"],
        "year": ["year", "published_year"],
        "loan_id": ["loan_id", "id"]
    }

    kwargs = {}
    for param in params:
        if param in values:
            kwargs[param] = values[param]
            continue

        for key, alternatives in aliases.items():
            if param in alternatives and key in values:
                kwargs[param] = values[key]
                break

    return method(**kwargs)


# ==============================
# FLASK APP
# ==============================

def create_app(library=None):
    app = Flask(__name__)
    app.secret_key = "izatillo-library-secret"

    if library is None:
        try:
            from library.core import Library
            library = Library()
        except (ImportError, ModuleNotFoundError):
            library = DemoLibrary()

    app.config["LIBRARY"] = library

    def lib():
        return app.config["LIBRARY"]

    def books():
        return as_list(lib().books.list_books())

    def members():
        return as_list(lib().members.list_members())

    def loans():
        return as_list(lib().loans.active_loans())

    def find_book(isbn):
        return next(
            (b for b in books()
             if str(get_value(b, "isbn")) == str(isbn)),
            None
        )

    def overdue(loan):
        due = get_value(loan, "due_date", "return_date")
        if isinstance(due, str):
            due = date.fromisoformat(due)
        if isinstance(due, datetime):
            due = due.date()
        return isinstance(due, date) and due < date.today()

    @app.errorhandler(LibraryError)
    def handle_library_error(error):
        flash(str(error), "danger")
        return redirect(request.referrer or url_for("home"))

    # ==============================
    # BOSH SAHIFA
    # ==============================

    @app.route("/")
    def home():
        all_loans = loans()
        late = [l for l in all_loans if overdue(l)]

        return render_template(
            "index.html",
            total_books=len(books()),
            total_members=len(members()),
            active_loans=len(all_loans),
            overdue_count=len(late),
            overdue_loans=late
        )

    # ==============================
    # KITOBLAR
    # ==============================

    @app.route("/books")
    def book_list():
        q = request.args.get("q", "").strip().lower()
        sort = request.args.get("sort", "title")

        result = books()

        if q:
            result = [
                b for b in result
                if q in str(get_value(b, "title", "name")).lower()
                or q in str(get_value(b, "author")).lower()
                or q in str(get_value(b, "isbn")).lower()
            ]

        if sort in ("title", "author", "year", "isbn"):
            result.sort(
                key=lambda b: str(get_value(b, sort)).lower()
            )

        return render_template(
            "books.html",
            books=result,
            q=q,
            sort=sort
        )

    @app.route("/books/add", methods=["GET", "POST"])
    def book_add():
        if request.method == "POST":
            data = {
                "isbn": request.form.get("isbn", "").strip(),
                "title": request.form.get("title", "").strip(),
                "author": request.form.get("author", "").strip(),
                "year": request.form.get("year", "").strip(),
                "quantity": request.form.get("quantity", "").strip()
            }

            if not all(data.values()):
                flash("Barcha maydonlarni to'ldiring!", "danger")
                return render_template("book_add.html", form=data)

            try:
                data["year"] = int(data["year"])
                data["quantity"] = int(data["quantity"])

                if data["year"] < 0 or data["quantity"] < 1:
                    raise ValueError

                call_service(lib().books.add_book, data)
                flash("Kitob muvaffaqiyatli qo'shildi!", "success")
                return redirect(url_for("book_list"))

            except ValueError:
                flash("Yil va miqdorni to'g'ri kiriting!", "danger")
            except LibraryError:
                raise

            return render_template("book_add.html", form=data)

        return render_template("book_add.html", form={})

    @app.route("/books/<isbn>/delete", methods=["POST"])
    def book_delete(isbn):
        call_service(lib().books.remove_book, {"isbn": isbn})
        flash("Kitob o'chirildi!", "success")
        return redirect(url_for("book_list"))

    # ==============================
    # A'ZOLAR
    # ==============================

    @app.route("/members", methods=["GET", "POST"])
    def member_list():
        form = {}

        if request.method == "POST":
            form = {
                "name": request.form.get("name", "").strip(),
                "phone": request.form.get("phone", "").strip()
            }

            if not all(form.values()):
                flash("Ism va telefon raqamni kiriting!", "danger")
            else:
                call_service(lib().members.add_member, form)
                flash("Yangi a'zo qo'shildi!", "success")
                return redirect(url_for("member_list"))

        return render_template(
            "members.html",
            members=members(),
            form=form
        )

    @app.route("/members/<int:member_id>")
    def member_detail(member_id):
        member = lib().members.get_member(member_id)

        member_loans = [
            l for l in loans()
            if str(get_value(l, "member_id")) == str(member_id)
        ]

        return render_template(
            "member_detail.html",
            member=member,
            loans=member_loans,
            find_book=find_book
        )

    # ==============================
    # KITOB BERISH
    # ==============================

    @app.route("/borrow", methods=["GET", "POST"])
    def borrow():
        if request.method == "POST":
            member_id = request.form.get("member_id", "").strip()
            isbn = request.form.get("isbn", "").strip()

            if not member_id or not isbn:
                flash("A'zo va kitobni tanlang!", "danger")
            else:
                call_service(
                    lib().loans.borrow_book,
                    {
                        "member_id": int(member_id),
                        "isbn": isbn
                    }
                )
                flash("Kitob a'zoga berildi!", "success")
                return redirect(url_for("home"))

        return render_template(
            "borrow.html",
            members=members(),
            books=books()
        )

    # ==============================
    # KITOB QAYTARISH
    # ==============================

    @app.route("/return/<int:loan_id>", methods=["POST"])
    def return_book(loan_id):
        fine = call_service(
            lib().loans.return_book,
            {"loan_id": loan_id}
        )

        if fine:
            flash(f"Kitob qaytarildi. Jarima: {fine} so'm", "warning")
        else:
            flash("Kitob muvaffaqiyatli qaytarildi!", "success")

        return redirect(request.referrer or url_for("home"))

    # ==============================
    # JSON API
    # ==============================

    @app.route("/api/books")
    def api_books():
        return jsonify([as_dict(b) for b in books()])

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
