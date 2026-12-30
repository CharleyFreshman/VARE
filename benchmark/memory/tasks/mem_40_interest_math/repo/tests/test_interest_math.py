from interest_math import weighted_rate_avg, interest_on, split_interest
from interest_report import build_interest_report


def test_rate_half_up_positive():
    assert interest_on(50, 100) == 1
    assert interest_on(10000, 250) == 250


def test_split_distributes_remainder():
    assert split_interest(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_interest_report([1000, 0, -200], 0) == {"principal": 800, "interest_due": 0, "balance": 800, "active_accounts": 1, "avg_balance": 800}
