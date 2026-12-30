from rebate_math import weighted_mean, rebate_cents, distribute_total
from rebate_report import build_rebate_report


def test_rate_half_up_positive():
    assert rebate_cents(50, 100) == 1
    assert rebate_cents(10000, 250) == 250


def test_split_distributes_remainder():
    assert distribute_total(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_rebate_report([1000, 0, -200], 0) == {"gross": 800, "rebate": 0, "net": 800, "positive_count": 1, "avg_net": 800}
