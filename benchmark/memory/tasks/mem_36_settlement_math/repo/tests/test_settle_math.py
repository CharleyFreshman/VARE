from settle_math import weighted_avg_int, settlement_fee, partition_total
from settle_report import build_settlement


def test_rate_half_up_positive():
    assert settlement_fee(50, 100) == 1
    assert settlement_fee(10000, 250) == 250


def test_split_distributes_remainder():
    assert partition_total(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_settlement([1000, 0, -200], 0) == {"total_in": 800, "fee_out": 0, "net_out": 800, "positive_rows": 1, "avg_net_out": 800}
