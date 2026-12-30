import pytest

from inventory import parse_stock
from statement import write_statement, balance


def test_prices_render_two_decimals_including_negative():
    inventory = parse_stock(
        [
            {"part_no": "s1", "site": "w", "stock": 1, "unit_cents": 1005},
            {"part_no": "s2", "site": "w", "stock": 1, "unit_cents": -1050},
            {"part_no": "s3", "site": "w", "stock": 1, "unit_cents": 5},
        ]
    )
    lines = write_statement(inventory).splitlines()
    assert lines[1] == "s1,w,1,10.05,"
    assert lines[2] == "s2,w,1,-10.50,"
    assert lines[3] == "s3,w,1,0.05,"


def test_warehouse_strip_and_default():
    inventory = parse_stock(
        [
            {"part_no": "s1", "site": "  east  ", "stock": 1},
            {"part_no": "s2", "site": "   ", "stock": 1},
            {"part_no": "s3", "stock": 1},
        ]
    )
    assert [e.site for e in inventory] == ["east", "CENTRAL", "CENTRAL"]


def test_qty_strings_accept_thousands_separators_and_reject_garbage():
    inventory = parse_stock(
        [
            {"part_no": "s1", "stock": " 1,200 "},
            {"part_no": "s2", "stock": "-30"},
            {"part_no": "s3", "stock": "  "},
        ]
    )
    assert [e.stock for e in inventory] == [1200, -30, 0]
    with pytest.raises(ValueError):
        parse_stock([{"part_no": "s1", "stock": "12x"}])


def test_note_none_and_csv_escaping():
    inventory = parse_stock(
        [
            {"part_no": "s1", "stock": 1, "label": None},
            {"part_no": "s2", "stock": 1, "label": 'x,y"z'},
        ]
    )
    lines = write_statement(inventory).splitlines()
    assert lines[1] == "s1,CENTRAL,1,0.00,"
    assert lines[2] == 's2,CENTRAL,1,0.00,"x,y""z"'


def test_totals_only_positive_rows():
    inventory = parse_stock(
        [
            {"part_no": "s1", "stock": 3, "unit_cents": 100},
            {"part_no": "s2", "stock": 0, "unit_cents": 500},
            {"part_no": "s3", "stock": 2, "unit_cents": 201},
            {"part_no": "s4", "stock": -4, "unit_cents": 900},
        ]
    )
    assert balance(inventory) == {
        "total_stock": 1,
        "usable": 2,
        "value_total_cents": 702,
        "avg_unit_cents": 150,
    }


def test_totals_without_active_rows():
    inventory = parse_stock(
        [
            {"part_no": "s1", "stock": 0, "unit_cents": 100},
            {"part_no": "s2", "stock": -2, "unit_cents": 999},
        ]
    )
    assert balance(inventory) == {
        "total_stock": -2,
        "usable": 0,
        "value_total_cents": 0,
        "avg_unit_cents": 0,
    }


def test_empty_input_and_order():
    assert write_statement([]) == "part_no,site,stock,price,label\n"
    inventory = parse_stock([{"part_no": "b", "stock": 1}, {"part_no": "a", "stock": 1}])
    assert [line.split(",")[0] for line in write_statement(inventory).splitlines()[1:]] == ["b", "a"]
