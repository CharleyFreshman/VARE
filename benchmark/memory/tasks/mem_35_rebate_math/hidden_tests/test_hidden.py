import pytest

from rebate_math import weighted_mean, rebate_cents, distribute_total
from rebate_report import build_rebate_report


def test_rate_symmetric_half_away_from_zero():
    assert rebate_cents(50, 100) == 1
    assert rebate_cents(-50, 100) == -1
    assert rebate_cents(150, 100) == 2
    assert rebate_cents(-150, 100) == -2
    assert rebate_cents(49, 100) == 0
    assert rebate_cents(0, 500) == 0
    assert rebate_cents(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        rebate_cents(100, -1)
    with pytest.raises(ValueError):
        rebate_cents(100, 1.5)
    with pytest.raises(ValueError):
        rebate_cents(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert distribute_total(10, 3) == [4, 3, 3]
    assert distribute_total(-5, 2) == [-2, -3]
    assert distribute_total(-6, 3) == [-2, -2, -2]
    assert sum(distribute_total(7, 4)) == 7
    with pytest.raises(ValueError):
        distribute_total(10, 0)
    with pytest.raises(ValueError):
        distribute_total(10, -3)
    with pytest.raises(ValueError):
        distribute_total(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert weighted_mean([(10, 1), (20, 3)]) == 17
    assert weighted_mean([(-1, 1), (0, 2)]) == -1
    assert weighted_mean([(5, 0), (100, 0)]) == 0
    assert weighted_mean([]) == 0
    with pytest.raises(ValueError):
        weighted_mean([(1, -1)])
    with pytest.raises(ValueError):
        weighted_mean([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_rebate_report([1000, 0, -500, 50], 100)
    assert result == {"gross": 550, "rebate": 10 + 0 - 5 + 1, "net": 544, "positive_count": 2, "avg_net": 272}
    empty = build_rebate_report([], 250)
    assert empty == {"gross": 0, "rebate": 0, "net": 0, "positive_count": 0, "avg_net": 0}


def test_statement_negative_average_floors():
    result = build_rebate_report([-10, 0], 0)
    assert result["net"] == -10 and result["positive_count"] == 0 and result["avg_net"] == 0
    result = build_rebate_report([-1, 0, 0], 0)
    assert result["positive_count"] == 0 and result["avg_net"] == 0
