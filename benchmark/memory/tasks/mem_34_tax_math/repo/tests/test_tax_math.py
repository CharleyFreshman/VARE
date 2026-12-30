from tax_math import average_weighted, tax_on, allocate_total
from tax_report import build_tax_report


def test_rate_half_up_positive():
    assert tax_on(50, 100) == 1
    assert tax_on(10000, 250) == 250


def test_split_distributes_remainder():
    assert allocate_total(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert build_tax_report([1000, 0, -200], 0) == {"total_cents": 800, "tax_cents": 0, "after_tax_cents": 800, "taxable": 1, "avg_after_tax_cents": 800}
