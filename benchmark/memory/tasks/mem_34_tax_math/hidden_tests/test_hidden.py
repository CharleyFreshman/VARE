import pytest

from tax_math import average_weighted, tax_on, allocate_total
from tax_report import build_tax_report


def test_rate_symmetric_half_away_from_zero():
    assert tax_on(50, 100) == 1
    assert tax_on(-50, 100) == -1
    assert tax_on(150, 100) == 2
    assert tax_on(-150, 100) == -2
    assert tax_on(49, 100) == 0
    assert tax_on(0, 500) == 0
    assert tax_on(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        tax_on(100, -1)
    with pytest.raises(ValueError):
        tax_on(100, 1.5)
    with pytest.raises(ValueError):
        tax_on(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert allocate_total(10, 3) == [4, 3, 3]
    assert allocate_total(-5, 2) == [-2, -3]
    assert allocate_total(-6, 3) == [-2, -2, -2]
    assert sum(allocate_total(7, 4)) == 7
    with pytest.raises(ValueError):
        allocate_total(10, 0)
    with pytest.raises(ValueError):
        allocate_total(10, -3)
    with pytest.raises(ValueError):
        allocate_total(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert average_weighted([(10, 1), (20, 3)]) == 17
    assert average_weighted([(-1, 1), (0, 2)]) == -1
    assert average_weighted([(5, 0), (100, 0)]) == 0
    assert average_weighted([]) == 0
    with pytest.raises(ValueError):
        average_weighted([(1, -1)])
    with pytest.raises(ValueError):
        average_weighted([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = build_tax_report([1000, 0, -500, 50], 100)
    assert result == {"total_cents": 550, "tax_cents": 10 + 0 - 5 + 1, "after_tax_cents": 544, "taxable": 2, "avg_after_tax_cents": 272}
    empty = build_tax_report([], 250)
    assert empty == {"total_cents": 0, "tax_cents": 0, "after_tax_cents": 0, "taxable": 0, "avg_after_tax_cents": 0}


def test_statement_negative_average_floors():
    result = build_tax_report([-10, 0], 0)
    assert result["after_tax_cents"] == -10 and result["taxable"] == 0 and result["avg_after_tax_cents"] == 0
    result = build_tax_report([-1, 0, 0], 0)
    assert result["taxable"] == 0 and result["avg_after_tax_cents"] == 0
