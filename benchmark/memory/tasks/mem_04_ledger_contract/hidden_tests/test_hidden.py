import pytest

from entries import parse_entries
from report import render, totals


def test_prices_render_two_decimals_including_negative():
    entries = parse_entries(
        [
            {"sku": "s1", "warehouse": "w", "qty": 1, "price_cents": 1005},
            {"sku": "s2", "warehouse": "w", "qty": 1, "price_cents": -1050},
            {"sku": "s3", "warehouse": "w", "qty": 1, "price_cents": 5},
        ]
    )
    lines = render(entries).splitlines()
    assert lines[1] == "s1,w,1,10.05,"
    assert lines[2] == "s2,w,1,-10.50,"
    assert lines[3] == "s3,w,1,0.05,"


def test_warehouse_strip_and_default():
    entries = parse_entries(
        [
            {"sku": "s1", "warehouse": "  east  ", "qty": 1},
            {"sku": "s2", "warehouse": "   ", "qty": 1},
            {"sku": "s3", "qty": 1},
        ]
    )
    assert [e.warehouse for e in entries] == ["east", "MAIN", "MAIN"]


def test_qty_strings_accept_thousands_separators_and_reject_garbage():
    entries = parse_entries(
        [
            {"sku": "s1", "qty": " 1,200 "},
            {"sku": "s2", "qty": "-30"},
            {"sku": "s3", "qty": "  "},
        ]
    )
    assert [e.qty for e in entries] == [1200, -30, 0]
    with pytest.raises(ValueError):
        parse_entries([{"sku": "s1", "qty": "12x"}])


def test_note_none_and_csv_escaping():
    entries = parse_entries(
        [
            {"sku": "s1", "qty": 1, "note": None},
            {"sku": "s2", "qty": 1, "note": 'x,y"z'},
        ]
    )
    lines = render(entries).splitlines()
    assert lines[1] == "s1,MAIN,1,0.00,"
    assert lines[2] == 's2,MAIN,1,0.00,"x,y""z"'


def test_totals_only_positive_rows():
    entries = parse_entries(
        [
            {"sku": "s1", "qty": 3, "price_cents": 100},
            {"sku": "s2", "qty": 0, "price_cents": 500},
            {"sku": "s3", "qty": 2, "price_cents": 201},
            {"sku": "s4", "qty": -4, "price_cents": 900},
        ]
    )
    assert totals(entries) == {
        "total_qty": 1,
        "active": 2,
        "value_cents": 702,
        "avg_price_cents": 150,
    }


def test_totals_without_active_rows():
    entries = parse_entries(
        [
            {"sku": "s1", "qty": 0, "price_cents": 100},
            {"sku": "s2", "qty": -2, "price_cents": 999},
        ]
    )
    assert totals(entries) == {
        "total_qty": -2,
        "active": 0,
        "value_cents": 0,
        "avg_price_cents": 0,
    }


def test_empty_input_and_order():
    assert render([]) == "sku,warehouse,qty,price,note\n"
    entries = parse_entries([{"sku": "b", "qty": 1}, {"sku": "a", "qty": 1}])
    assert [line.split(",")[0] for line in render(entries).splitlines()[1:]] == ["b", "a"]
