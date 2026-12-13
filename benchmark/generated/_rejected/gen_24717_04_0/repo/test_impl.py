import pytest
from impl import calculate_cursor


def test_normal_pagination():
    # 正常分页：第2页，每页5项，从索引5开始
    assert calculate_cursor(2, 5, 20) == 5


def test_page_exceeds_total():
    # 页码超过总页数：请求第5页，每页10项，总共30项
    # 总页数为3，实际应返回第3页的游标
    assert calculate_cursor(5, 10, 30) == 20


def test_zero_total_count():
    # 总项目数为0时，游标应为0
    assert calculate_cursor(1, 10, 0) == 0