from commission_math import weighted_average, commission_on, split_commission
from commission_report import build_commission_report


def test_rate_half_up_positive():
    assert commission_on(50, 100) == 1
    assert commission_on(10000, 250) == 250


def test_split_distributes_remainder():
    assert split_commission(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_commission_report([1000, 0, -200], 0) == {"sales_cents": 800, "commission_cents": 0, "payout_cents": 800, "paying_rows": 1, "avg_payout_cents": 800}
