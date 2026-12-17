from datetime import datetime

import pytest

from library.utils.validators import (
    is_non_empty,
    is_valid_email,
    is_valid_isbn,
    is_valid_name,
    is_valid_phone,
    is_valid_year,
)

CASES = [
    (is_non_empty,
     ["a", " kitob ", "0"],
     ["", "   ", "\t\n", None, 5]),
    (is_valid_name,
     ["Ali", "G'ulom Aliyev", "O‘tkir", "Oʻtkir", "G`ani"],
     ["", "A", "Ali2", "''", "Ali!", None, 12]),
    (is_valid_year,
     [1000, 2020, datetime.now().year],
     [999, datetime.now().year + 1, 3000, "2020", 2020.0, True, None]),
    (is_valid_isbn,
     ["978-0-13-235088-4", "9780132350884", "0-13-235088-2"],
     ["12345", "", "978-0-13-23508X-4", "²²²²²²²²²²", None, 9780132350884]),
    (is_valid_phone,
     ["+998901234567", "+998 90 123 45 67", "+998 (90) 123-45-67"],
     ["998901234567", "+99890123456", "+9989012345678", "+7 901 234 56 78",
      "+998 90 abc 45 67", None, 998901234567]),
    (is_valid_email,
     ["ali@mail.uz", "a.b@gmail.com", "x@sub.domain.org"],
     ["ali@mail", "@mail.uz", "ali@", "a@@mail.uz", "ali@.uz", "ali@mail.",
      "ali @mail.uz", None, 1]),
]


@pytest.mark.parametrize(
    "func, value", [(f, v) for f, good, _ in CASES for v in good]
)
def test_valid(func, value):
    assert func(value) is True


@pytest.mark.parametrize(
    "func, value", [(f, v) for f, _, bad in CASES for v in bad]
)
def test_invalid(func, value):
    assert func(value) is False
