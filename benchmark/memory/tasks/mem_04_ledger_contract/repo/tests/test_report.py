from entries import parse_entries
from report import render

rows = [
    {"sku": "s1", "warehouse": "w-a", "qty": 2, "price_cents": 1000, "note": "ok"},
    {"sku": "s2", "warehouse": "w-a", "qty": 0, "price_cents": 500, "note": None},
]
entries = parse_entries(rows)


def test_csv_header_and_row_order():
    lines = render(entries).strip().split("\n")
    assert lines[0] == "sku,warehouse,qty,price,note"
    assert lines[1] == "s1,w-a,2,10.00,ok"
    assert lines[2].startswith("s2,w-a,0,")


def test_missing_note_is_empty_field():
    lines = render(entries).strip().split("\n")
    assert lines[2] == "s2,w-a,0,5.00,"
