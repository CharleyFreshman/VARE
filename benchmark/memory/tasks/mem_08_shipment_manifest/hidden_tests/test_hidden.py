import pytest

from manifest import read_lines
from sheet import to_sheet, aggregate


def test_prices_render_two_decimals_including_negative():
    manifest = read_lines(
        [
            {"item_code": "s1", "depot": "w", "cartons": 1, "cost_cents": 1005},
            {"item_code": "s2", "depot": "w", "cartons": 1, "cost_cents": -1050},
            {"item_code": "s3", "depot": "w", "cartons": 1, "cost_cents": 5},
        ]
    )
    lines = to_sheet(manifest).splitlines()
    assert lines[1] == "s1,w,1,10.05,"
    assert lines[2] == "s2,w,1,-10.50,"
    assert lines[3] == "s3,w,1,0.05,"


def test_warehouse_strip_and_default():
    manifest = read_lines(
        [
            {"item_code": "s1", "depot": "  east  ", "cartons": 1},
            {"item_code": "s2", "depot": "   ", "cartons": 1},
            {"item_code": "s3", "cartons": 1},
        ]
    )
    assert [e.depot for e in manifest] == ["east", "HUB", "HUB"]


def test_qty_strings_accept_thousands_separators_and_reject_garbage():
    manifest = read_lines(
        [
            {"item_code": "s1", "cartons": " 1,200 "},
            {"item_code": "s2", "cartons": "-30"},
            {"item_code": "s3", "cartons": "  "},
        ]
    )
    assert [e.cartons for e in manifest] == [1200, -30, 0]
    with pytest.raises(ValueError):
        read_lines([{"item_code": "s1", "cartons": "12x"}])


def test_note_none_and_csv_escaping():
    manifest = read_lines(
        [
            {"item_code": "s1", "cartons": 1, "remark": None},
            {"item_code": "s2", "cartons": 1, "remark": 'x,y"z'},
        ]
    )
    lines = to_sheet(manifest).splitlines()
    assert lines[1] == "s1,HUB,1,0.00,"
    assert lines[2] == 's2,HUB,1,0.00,"x,y""z"'


def test_totals_only_positive_rows():
    manifest = read_lines(
        [
            {"item_code": "s1", "cartons": 3, "cost_cents": 100},
            {"item_code": "s2", "cartons": 0, "cost_cents": 500},
            {"item_code": "s3", "cartons": 2, "cost_cents": 201},
            {"item_code": "s4", "cartons": -4, "cost_cents": 900},
        ]
    )
    assert aggregate(manifest) == {
        "total_cartons": 1,
        "shipped": 2,
        "total_cost_cents": 702,
        "avg_cost_cents": 150,
    }


def test_totals_without_active_rows():
    manifest = read_lines(
        [
            {"item_code": "s1", "cartons": 0, "cost_cents": 100},
            {"item_code": "s2", "cartons": -2, "cost_cents": 999},
        ]
    )
    assert aggregate(manifest) == {
        "total_cartons": -2,
        "shipped": 0,
        "total_cost_cents": 0,
        "avg_cost_cents": 0,
    }


def test_empty_input_and_order():
    assert to_sheet([]) == "item_code,depot,cartons,price,remark\n"
    manifest = read_lines([{"item_code": "b", "cartons": 1}, {"item_code": "a", "cartons": 1}])
    assert [line.split(",")[0] for line in to_sheet(manifest).splitlines()[1:]] == ["b", "a"]
