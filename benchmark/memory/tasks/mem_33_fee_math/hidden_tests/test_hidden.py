import pytest

from calc import weighted_avg, apply_rate, split_total
from statement import summarize


def test_rate_symmetric_half_away_from_zero():
    assert apply_rate(50, 100) == 1
    assert apply_rate(-50, 100) == -1
    assert apply_rate(150, 100) == 2
    assert apply_rate(-150, 100) == -2
    assert apply_rate(49, 100) == 0
    assert apply_rate(0, 500) == 0
    assert apply_rate(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        apply_rate(100, -1)
    with pytest.raises(ValueError):
        apply_rate(100, 1.5)
    with pytest.raises(ValueError):
        apply_rate(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert split_total(10, 3) == [4, 3, 3]
    assert split_total(-5, 2) == [-2, -3]
    assert split_total(-6, 3) == [-2, -2, -2]
    assert sum(split_total(7, 4)) == 7
    with pytest.raises(ValueError):
        split_total(10, 0)
    with pytest.raises(ValueError):
        split_total(10, -3)
    with pytest.raises(ValueError):
        split_total(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert weighted_avg([(10, 1), (20, 3)]) == 17
    assert weighted_avg([(-1, 1), (0, 2)]) == -1
    assert weighted_avg([(5, 0), (100, 0)]) == 0
    assert weighted_avg([]) == 0
    with pytest.raises(ValueError):
        weighted_avg([(1, -1)])
    with pytest.raises(ValueError):
        weighted_avg([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = summarize([1000, 0, -500, 50], 100)
    assert result == {"gross_cents": 550, "fee_cents": 10 + 0 - 5 + 1, "net_cents": 544, "positive": 2, "avg_net_cents": 272}
    empty = summarize([], 250)
    assert empty == {"gross_cents": 0, "fee_cents": 0, "net_cents": 0, "positive": 0, "avg_net_cents": 0}


def test_statement_negative_average_floors():
    result = summarize([-10, 0], 0)
    assert result["net_cents"] == -10 and result["positive"] == 0 and result["avg_net_cents"] == 0
    result = summarize([-1, 0, 0], 0)
    assert result["positive"] == 0 and result["avg_net_cents"] == 0
