from aggregate import by_category
from formatter import format_totals
from loader import load_rows

LINES = ["category,amount", "a,10", "b,5"]


def test_load_rows():
    assert load_rows(LINES) == [
        {"category": "a", "amount": "10"},
        {"category": "b", "amount": "5"},
    ]


def test_totals_sorted_desc():
    assert format_totals(by_category(load_rows(LINES))) == "a=10.00\nb=5.00"
