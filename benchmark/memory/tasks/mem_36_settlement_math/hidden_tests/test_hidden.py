import pytest

from settle_math import weighted_avg_int, settlement_fee, partition_total
from settle_report import build_settlement


def test_rate_symmetric_half_away_from_zero():
    assert settlement_fee(50, 100) == 1
    assert settlement_fee(-50, 100) == -1
    assert settlement_fee(150, 100) == 2
    assert settlement_fee(-150, 100) == -2
    assert settlement_fee(49, 100) == 0
    assert settlement_fee(0, 500) == 0
    assert settlement_fee(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        settlement_fee(100, -1)
    with pytest.raises(ValueError):
        settlement_fee(100, 1.5)
    with pytest.raises(ValueError):
        settlement_fee(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert partition_total(10, 3) == [4, 3, 3]
    assert partition_total(-5, 2) == [-2, -3]
    assert partition_total(-6, 3) == [-2, -2, -2]
    assert sum(partition_total(7, 4)) == 7
    with pytest.raises(ValueError):
        partition_total(10, 0)
    with pytest.raises(ValueError):
        partition_total(10, -3)
    with pytest.raises(ValueError):
        partition_total(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert weighted_avg_int([(10, 1), (20, 3)]) == 17
    assert weighted_avg_int([(-1, 1), (0, 2)]) == -1
    assert weighted_avg_int([(5, 0), (100, 0)]) == 0
    assert weighted_avg_int([]) == 0
    with pytest.raises(ValueError):
        weighted_avg_int([(1, -1)])
    with pytest.raises(ValueError):
        weighted_avg_int([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_settlement([1000, 0, -500, 50], 100)
    assert result == {"total_in": 550, "fee_out": 10 + 0 - 5 + 1, "net_out": 544, "positive_rows": 2, "avg_net_out": 272}
    empty = build_settlement([], 250)
    assert empty == {"total_in": 0, "fee_out": 0, "net_out": 0, "positive_rows": 0, "avg_net_out": 0}


def test_statement_negative_average_floors():
    result = build_settlement([-10, 0], 0)
    assert result["net_out"] == -10 and result["positive_rows"] == 0 and result["avg_net_out"] == 0
    result = build_settlement([-1, 0, 0], 0)
    assert result["positive_rows"] == 0 and result["avg_net_out"] == 0
