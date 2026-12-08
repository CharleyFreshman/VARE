from pager import page_count, page_slice
from report import page_report


def test_second_page():
    assert page_slice([1, 2, 3, 4, 5], 2, 2) == [3, 4]


def test_last_partial_page():
    assert page_slice([1, 2, 3, 4, 5], 3, 2) == [5]


def test_out_of_range_is_empty():
    assert page_slice([1, 2], 9, 2) == []


def test_page_count_unchanged():
    assert page_count([1, 2, 3, 4, 5], 2) == 3
    assert page_count([], 2) == 0


def test_report_second_page():
    assert page_report(["a", "b", "c"], 2, 2) == ["c"]
