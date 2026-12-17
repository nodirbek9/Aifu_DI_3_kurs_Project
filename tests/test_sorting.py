from types import SimpleNamespace

import pytest

from library.services.sorting import (
    my_sort,
    sort_books,
    sort_by_multiple,
    sort_members,
    top_available,
)


def book(title, author="A", year=2000, available=1):
    return SimpleNamespace(title=title, author=author, year=year, available=available)


def titles(books):
    return [b.title for b in books]


def test_sort_books_ignores_case_and_keeps_original():
    books = [book("bobur"), book("Alisher")]
    assert titles(sort_books(books)) == ["Alisher", "bobur"]
    assert titles(books) == ["bobur", "Alisher"]


@pytest.mark.parametrize("reverse, expected", [(False, ["b", "c", "a"]), (True, ["c", "b", "a"])])
def test_sort_books_puts_none_last(reverse, expected):
    books = [book("a", year=None), book("b", year=1990), book("c", year=2000)]
    assert titles(sort_books(books, "year", reverse)) == expected


def test_sort_by_multiple_with_none():
    books = [book("a", year=None), book("b", year=1990), book("c", year=None)]
    assert titles(sort_by_multiple(books, ["author", "year"])) == ["b", "a", "c"]


def test_wrong_key():
    with pytest.raises(ValueError):
        sort_books([], "price")


def test_sort_members_by_books_count():
    members = [SimpleNamespace(borrowed_isbns=["1", "2"]), SimpleNamespace(borrowed_isbns=[])]
    assert sort_members(members, "books_count") == [members[1], members[0]]


def test_top_available():
    books = [book("a", available=1), book("b", available=5)]
    assert titles(top_available(books, 1)) == ["b"]


def test_my_sort():
    assert my_sort([5, 2, 9, 1]) == [1, 2, 5, 9]
    assert my_sort([]) == []