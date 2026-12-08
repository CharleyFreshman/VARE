from aggregate import by_category
from formatter import format_totals
from loader import load_rows


def test_skip_non_positive_and_garbage():
    rows = load_rows(["category,amount", "a,10", "a,-5", "a,x", "b,0", "b,7"])
    assert by_category(rows) == {"a": 10.0, "b": 7.0}


def test_tie_sorted_by_name():
    rows = load_rows(["category,amount", "b,2", "a,2"])
    assert format_totals(by_category(rows)) == "a=2.00\nb=2.00"


def test_rounding():
    rows = load_rows(["category,amount", "a,0.1", "a,0.2"])
    assert format_totals(by_category(rows)) == "a=0.30"


def test_header_and_values_stripped():
    rows = load_rows(["category, amount", " a , 3 "])
    assert by_category(rows) == {"a": 3.0}


def test_empty_rows():
    assert format_totals(by_category(load_rows(["category,amount"]))) == ""


def test_malformed_line_skipped():
    rows = load_rows(["category,amount", "a", "b,4"])
    assert by_category(rows) == {"b": 4.0}


def test_blank_line_skipped():
    rows = load_rows(["category,amount", "", "c,1"])
    assert by_category(rows) == {"c": 1.0}
