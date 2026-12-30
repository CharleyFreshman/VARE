from revenue_math import mean_weighted, share_of, divide_total
from revenue_report import build_revenue_report


def test_rate_half_up_positive():
    assert share_of(50, 100) == 1
    assert share_of(10000, 250) == 250


def test_split_distributes_remainder():
    assert divide_total(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_revenue_report([1000, 0, -200], 0) == {"total_revenue": 800, "owner_share": 0, "remaining": 800, "positive_entries": 1, "avg_remaining": 800}
