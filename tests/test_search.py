"""library/services/search.py moduli uchun unit testlar."""

import pytest

from library.services.search import (
    find_by_isbn,
    search,
    search_by_author,
    search_by_title,
    search_by_year,
    search_many,
)


class FakeBook:
    """Testlash uchun vaqtinchalik soxta Book klassi."""

    def __init__(self, isbn, title, author, year):
        self.isbn, self.title, self.author, self.year = isbn, title, author, year

    def __repr__(self):
        return f"FakeBook({self.title!r})"


@pytest.fixture
def books():
    return [
        FakeBook("978-0-13", "Xamsa", "Alisher Navoiy", 1485),
        FakeBook("978-0-14", "Layli va Majnun", "Alisher Navoiy", 1484),
        FakeBook("2", "Boburnoma", "Bobur", 1530),
    ]


# --- nom bo'yicha ---------------------------------------------------------

def test_search_by_title_case_insensitive(books):
    assert search_by_title(books, "XAM") == [books[0]]
    assert search_by_title(books, "majnun") == [books[1]]


def test_search_by_title_strips_spaces(books):
    assert search_by_title(books, "  boburnoma  ") == [books[2]]


def test_search_by_title_empty_returns_all_as_new_list(books):
    result = search_by_title(books, "")
    assert result == books
    assert result is not books


def test_search_by_title_no_match(books):
    assert search_by_title(books, "yo'q kitob") == []


# --- muallif bo'yicha -----------------------------------------------------

def test_search_by_author(books):
    assert search_by_author(books, "navoiy") == [books[0], books[1]]


def test_search_by_author_case_and_spaces(books):
    assert search_by_author(books, "  NAVOIY ") == [books[0], books[1]]


def test_search_by_author_fuzzy_typo(books):
    assert search_by_author(books, "navoy") == []
    assert search_by_author(books, "navoy", fuzzy=True) == [books[0], books[1]]


# --- yil bo'yicha ---------------------------------------------------------

def test_search_by_year_exact(books):
    assert search_by_year(books, 1485) == [books[0]]


def test_search_by_year_range_inclusive(books):
    assert search_by_year(books, 1484, 1485) == [books[0], books[1]]


def test_search_by_year_range_without_matches(books):
    assert search_by_year(books, 1600, 1700) == []


# --- ISBN bo'yicha --------------------------------------------------------

def test_find_by_isbn_ignores_hyphens(books):
    assert find_by_isbn(books, "978013") is books[0]
    assert find_by_isbn(books, "978-0-13") is books[0]
    assert find_by_isbn(books, "9-7-8-0-1-3") is books[0]


def test_find_by_isbn_not_found_returns_none(books):
    assert find_by_isbn(books, "999") is None


# --- umumiy va ko'p shartli qidiruv ---------------------------------------

def test_search_matches_title_author_or_isbn(books):
    assert search(books, "bobur") == [books[2]]      # muallif va nom
    assert search(books, "xamsa") == [books[0]]      # nom
    assert search(books, "978-0-14") == [books[1]]   # ISBN


def test_search_many_combines_filters(books):
    result = search_many(books, author="navoiy", year_from=1485)
    assert result == [books[0]]


def test_search_many_without_filters_returns_all(books):
    result = search_many(books)
    assert result == books
    assert result is not books


def test_search_many_unknown_filter_raises(books):
    with pytest.raises(TypeError):
        search_many(books, avtor="navoiy")


# --- asl ro'yxat o'zgarmasligi --------------------------------------------

def test_original_list_is_not_modified(books):
    snapshot = list(books)
    search_by_title(books, "x")
    search_by_author(books, "navoiy")
    search_by_year(books, 1484, 1530)
    search(books, "bobur")
    search_many(books, year_from=1500)
    assert books == snapshot
