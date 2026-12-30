import pytest

from commission_math import weighted_average, commission_on, split_commission
from commission_report import build_commission_report


def test_rate_symmetric_half_away_from_zero():
    assert commission_on(50, 100) == 1
    assert commission_on(-50, 100) == -1
    assert commission_on(150, 100) == 2
    assert commission_on(-150, 100) == -2
    assert commission_on(49, 100) == 0
    assert commission_on(0, 500) == 0
    assert commission_on(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        commission_on(100, -1)
    with pytest.raises(ValueError):
        commission_on(100, 1.5)
    with pytest.raises(ValueError):
        commission_on(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert split_commission(10, 3) == [4, 3, 3]
    assert split_commission(-5, 2) == [-2, -3]
    assert split_commission(-6, 3) == [-2, -2, -2]
    assert sum(split_commission(7, 4)) == 7
    with pytest.raises(ValueError):
        split_commission(10, 0)
    with pytest.raises(ValueError):
        split_commission(10, -3)
    with pytest.raises(ValueError):
        split_commission(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert weighted_average([(10, 1), (20, 3)]) == 17
    assert weighted_average([(-1, 1), (0, 2)]) == -1
    assert weighted_average([(5, 0), (100, 0)]) == 0
    assert weighted_average([]) == 0
    with pytest.raises(ValueError):
        weighted_average([(1, -1)])
    with pytest.raises(ValueError):
        weighted_average([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_commission_report([1000, 0, -500, 50], 100)
    assert result == {"sales_cents": 550, "commission_cents": 10 + 0 - 5 + 1, "payout_cents": 544, "paying_rows": 2, "avg_payout_cents": 272}
    empty = build_commission_report([], 250)
    assert empty == {"sales_cents": 0, "commission_cents": 0, "payout_cents": 0, "paying_rows": 0, "avg_payout_cents": 0}


def test_statement_negative_average_floors():
    result = build_commission_report([-10, 0], 0)
    assert result["payout_cents"] == -10 and result["paying_rows"] == 0 and result["avg_payout_cents"] == 0
    result = build_commission_report([-1, 0, 0], 0)
    assert result["paying_rows"] == 0 and result["avg_payout_cents"] == 0
