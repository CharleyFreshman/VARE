import pytest

from payout_math import average_weighted_int, payout_fee, allocate_payout
from payout_report import build_payout_report


def test_rate_symmetric_half_away_from_zero():
    assert payout_fee(50, 100) == 1
    assert payout_fee(-50, 100) == -1
    assert payout_fee(150, 100) == 2
    assert payout_fee(-150, 100) == -2
    assert payout_fee(49, 100) == 0
    assert payout_fee(0, 500) == 0
    assert payout_fee(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        payout_fee(100, -1)
    with pytest.raises(ValueError):
        payout_fee(100, 1.5)
    with pytest.raises(ValueError):
        payout_fee(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert allocate_payout(10, 3) == [4, 3, 3]
    assert allocate_payout(-5, 2) == [-2, -3]
    assert allocate_payout(-6, 3) == [-2, -2, -2]
    assert sum(allocate_payout(7, 4)) == 7
    with pytest.raises(ValueError):
        allocate_payout(10, 0)
    with pytest.raises(ValueError):
        allocate_payout(10, -3)
    with pytest.raises(ValueError):
        allocate_payout(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert average_weighted_int([(10, 1), (20, 3)]) == 17
    assert average_weighted_int([(-1, 1), (0, 2)]) == -1
    assert average_weighted_int([(5, 0), (100, 0)]) == 0
    assert average_weighted_int([]) == 0
    with pytest.raises(ValueError):
        average_weighted_int([(1, -1)])
    with pytest.raises(ValueError):
        average_weighted_int([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_payout_report([1000, 0, -500, 50], 100)
    assert result == {"gross_payout": 550, "fee_due": 10 + 0 - 5 + 1, "net_payout": 544, "earners": 2, "avg_payout": 272}
    empty = build_payout_report([], 250)
    assert empty == {"gross_payout": 0, "fee_due": 0, "net_payout": 0, "earners": 0, "avg_payout": 0}


def test_statement_negative_average_floors():
    result = build_payout_report([-10, 0], 0)
    assert result["net_payout"] == -10 and result["earners"] == 0 and result["avg_payout"] == 0
    result = build_payout_report([-1, 0, 0], 0)
    assert result["earners"] == 0 and result["avg_payout"] == 0
