from calc import weighted_avg, apply_rate, split_total
from statement import summarize


def test_rate_half_up_positive():
    assert apply_rate(50, 100) == 1
    assert apply_rate(10000, 250) == 250


def test_split_distributes_remainder():
    assert split_total(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert summarize([1000, 0, -200], 0) == {"gross_cents": 800, "fee_cents": 0, "net_cents": 800, "positive": 1, "avg_net_cents": 800}
