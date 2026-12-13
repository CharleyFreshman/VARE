import pytest
from impl import calculate_cursor


def test_exact_page_boundary():
    # 总数刚好是页数的整数倍
    # 20项，每页5项，共5页，请求第5页
    assert calculate_cursor(5, 5, 20) == 20


def test_single_item():
    # 只有1项
    assert calculate_cursor(1, 10, 1) == 0


def test_page_size_one():
    # 每页1项
    assert calculate_cursor(3, 1, 5) == 2


def test_invalid_page_zero():
    # 页码为0时，应视为第1页
    assert calculate_cursor(0, 10, 25) == 0


def test_invalid_page_negative():
    # 负数页码应视为第1页
    assert calculate_cursor(-5, 10, 25) == 0


def test_invalid_page_size_zero():
    # 页大小为0时，使用默认值10
    assert calculate_cursor(2, 0, 25) == 10


def test_invalid_page_size_negative():
    # 负数页大小应使用默认值10
    assert calculate_cursor(2, -5, 25) == 10


def test_total_count_equals_page_size():
    # 总数等于页大小，只有1页
    assert calculate_cursor(1, 10, 10) == 0


def test_total_count_one_less_than_page_size():
    # 总数比页大小少1
    assert calculate_cursor(1, 10, 9) == 0


def test_large_page_request():
    # 极大页码请求
    assert calculate_cursor(1000, 10, 50) == 40