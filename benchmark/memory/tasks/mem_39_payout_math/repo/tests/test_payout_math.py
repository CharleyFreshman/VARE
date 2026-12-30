from payout_math import average_weighted_int, payout_fee, allocate_payout
from payout_report import build_payout_report


def test_rate_half_up_positive():
    assert payout_fee(50, 100) == 1
    assert payout_fee(10000, 250) == 250


def test_split_distributes_remainder():
    assert allocate_payout(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_payout_report([1000, 0, -200], 0) == {"gross_payout": 800, "fee_due": 0, "net_payout": 800, "earners": 1, "avg_payout": 800}
