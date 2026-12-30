import pytest

from interest_math import weighted_rate_avg, interest_on, split_interest
from interest_report import build_interest_report


def test_rate_symmetric_half_away_from_zero():
    assert interest_on(50, 100) == 1
    assert interest_on(-50, 100) == -1
    assert interest_on(150, 100) == 2
    assert interest_on(-150, 100) == -2
    assert interest_on(49, 100) == 0
    assert interest_on(0, 500) == 0
    assert interest_on(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        interest_on(100, -1)
    with pytest.raises(ValueError):
        interest_on(100, 1.5)
    with pytest.raises(ValueError):
        interest_on(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert split_interest(10, 3) == [4, 3, 3]
    assert split_interest(-5, 2) == [-2, -3]
    assert split_interest(-6, 3) == [-2, -2, -2]
    assert sum(split_interest(7, 4)) == 7
    with pytest.raises(ValueError):
        split_interest(10, 0)
    with pytest.raises(ValueError):
        split_interest(10, -3)
    with pytest.raises(ValueError):
        split_interest(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert weighted_rate_avg([(10, 1), (20, 3)]) == 17
    assert weighted_rate_avg([(-1, 1), (0, 2)]) == -1
    assert weighted_rate_avg([(5, 0), (100, 0)]) == 0
    assert weighted_rate_avg([]) == 0
    with pytest.raises(ValueError):
        weighted_rate_avg([(1, -1)])
    with pytest.raises(ValueError):
        weighted_rate_avg([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_interest_report([1000, 0, -500, 50], 100)
    assert result == {"principal": 550, "interest_due": 10 + 0 - 5 + 1, "balance": 544, "active_accounts": 2, "avg_balance": 272}
    empty = build_interest_report([], 250)
    assert empty == {"principal": 0, "interest_due": 0, "balance": 0, "active_accounts": 0, "avg_balance": 0}


def test_statement_negative_average_floors():
    result = build_interest_report([-10, 0], 0)
    assert result["balance"] == -10 and result["active_accounts"] == 0 and result["avg_balance"] == 0
    result = build_interest_report([-1, 0, 0], 0)
    assert result["active_accounts"] == 0 and result["avg_balance"] == 0
