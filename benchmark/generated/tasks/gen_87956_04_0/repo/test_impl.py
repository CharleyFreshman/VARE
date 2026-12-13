import pytest
from impl import paginate


def test_paginate_basic():
    data = list(range(1, 11))  # 10 items
    page, cursor = paginate(data, 3, 1)
    assert page == [1, 2, 3]
    assert cursor == 2


def test_paginate_last_page_partial():
    data = list(range(1, 11))  # 10 items
    page, cursor = paginate(data, 3, 4)
    assert page == [10]
    assert cursor is None


def test_paginate_page_out_of_range():
    data = list(range(1, 6))  # 5 items
    page, cursor = paginate(data, 3, 3)
    assert page == []
    assert cursor is None