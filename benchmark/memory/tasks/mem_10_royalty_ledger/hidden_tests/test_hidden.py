import pytest

from royalty_rows import load_royalty
from payout import render_payout, summarize


def test_prices_render_two_decimals_including_negative():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "region": "w", "copies": 1, "royalty_cents": 1005},
            {"isbn": "s2", "region": "w", "copies": 1, "royalty_cents": -1050},
            {"isbn": "s3", "region": "w", "copies": 1, "royalty_cents": 5},
        ]
    )
    lines = render_payout(royalty_rows).splitlines()
    assert lines[1] == "s1,w,1,10.05,"
    assert lines[2] == "s2,w,1,-10.50,"
    assert lines[3] == "s3,w,1,0.05,"


def test_warehouse_strip_and_default():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "region": "  east  ", "copies": 1},
            {"isbn": "s2", "region": "   ", "copies": 1},
            {"isbn": "s3", "copies": 1},
        ]
    )
    assert [e.region for e in royalty_rows] == ["east", "GLOBAL", "GLOBAL"]


def test_qty_strings_accept_thousands_separators_and_reject_garbage():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "copies": " 1,200 "},
            {"isbn": "s2", "copies": "-30"},
            {"isbn": "s3", "copies": "  "},
        ]
    )
    assert [e.copies for e in royalty_rows] == [1200, -30, 0]
    with pytest.raises(ValueError):
        load_royalty([{"isbn": "s1", "copies": "12x"}])


def test_note_none_and_csv_escaping():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "copies": 1, "annotation": None},
            {"isbn": "s2", "copies": 1, "annotation": 'x,y"z'},
        ]
    )
    lines = render_payout(royalty_rows).splitlines()
    assert lines[1] == "s1,GLOBAL,1,0.00,"
    assert lines[2] == 's2,GLOBAL,1,0.00,"x,y""z"'


def test_totals_only_positive_rows():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "copies": 3, "royalty_cents": 100},
            {"isbn": "s2", "copies": 0, "royalty_cents": 500},
            {"isbn": "s3", "copies": 2, "royalty_cents": 201},
            {"isbn": "s4", "copies": -4, "royalty_cents": 900},
        ]
    )
    assert summarize(royalty_rows) == {
        "total_copies": 1,
        "selling": 2,
        "payout_cents": 702,
        "avg_royalty_cents": 150,
    }


def test_totals_without_active_rows():
    royalty_rows = load_royalty(
        [
            {"isbn": "s1", "copies": 0, "royalty_cents": 100},
            {"isbn": "s2", "copies": -2, "royalty_cents": 999},
        ]
    )
    assert summarize(royalty_rows) == {
        "total_copies": -2,
        "selling": 0,
        "payout_cents": 0,
        "avg_royalty_cents": 0,
    }


def test_empty_input_and_order():
    assert render_payout([]) == "isbn,region,copies,price,annotation\n"
    royalty_rows = load_royalty([{"isbn": "b", "copies": 1}, {"isbn": "a", "copies": 1}])
    assert [line.split(",")[0] for line in render_payout(royalty_rows).splitlines()[1:]] == ["b", "a"]
