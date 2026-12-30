import pytest

from revenue_math import mean_weighted, share_of, divide_total
from revenue_report import build_revenue_report


def test_rate_symmetric_half_away_from_zero():
    assert share_of(50, 100) == 1
    assert share_of(-50, 100) == -1
    assert share_of(150, 100) == 2
    assert share_of(-150, 100) == -2
    assert share_of(49, 100) == 0
    assert share_of(0, 500) == 0
    assert share_of(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        share_of(100, -1)
    with pytest.raises(ValueError):
        share_of(100, 1.5)
    with pytest.raises(ValueError):
        share_of(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert divide_total(10, 3) == [4, 3, 3]
    assert divide_total(-5, 2) == [-2, -3]
    assert divide_total(-6, 3) == [-2, -2, -2]
    assert sum(divide_total(7, 4)) == 7
    with pytest.raises(ValueError):
        divide_total(10, 0)
    with pytest.raises(ValueError):
        divide_total(10, -3)
    with pytest.raises(ValueError):
        divide_total(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert mean_weighted([(10, 1), (20, 3)]) == 17
    assert mean_weighted([(-1, 1), (0, 2)]) == -1
    assert mean_weighted([(5, 0), (100, 0)]) == 0
    assert mean_weighted([]) == 0
    with pytest.raises(ValueError):
        mean_weighted([(1, -1)])
    with pytest.raises(ValueError):
        mean_weighted([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_revenue_report([1000, 0, -500, 50], 100)
    assert result == {"total_revenue": 550, "owner_share": 10 + 0 - 5 + 1, "remaining": 544, "positive_entries": 2, "avg_remaining": 272}
    empty = build_revenue_report([], 250)
    assert empty == {"total_revenue": 0, "owner_share": 0, "remaining": 0, "positive_entries": 0, "avg_remaining": 0}


def test_statement_negative_average_floors():
    result = build_revenue_report([-10, 0], 0)
    assert result["remaining"] == -10 and result["positive_entries"] == 0 and result["avg_remaining"] == 0
    result = build_revenue_report([-1, 0, 0], 0)
    assert result["positive_entries"] == 0 and result["avg_remaining"] == 0
