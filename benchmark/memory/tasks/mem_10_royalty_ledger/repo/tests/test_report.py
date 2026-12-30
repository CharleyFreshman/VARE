from royalty_rows import load_royalty
from payout import render_payout

rows = [
    {"isbn": "s1", "region": "w-a", "copies": 2, "royalty_cents": 1000, "annotation": "ok"},
    {"isbn": "s2", "region": "w-a", "copies": 0, "royalty_cents": 500, "annotation": None},
]
royalty_rows = load_royalty(rows)


def test_csv_header_and_row_order():
    lines = render_payout(royalty_rows).strip().split("\n")
    assert lines[0] == "isbn,region,copies,price,annotation"
    assert lines[1] == "s1,w-a,2,10.00,ok"
    assert lines[2].startswith("s2,w-a,0,")


def test_missing_note_is_empty_field():
    lines = render_payout(royalty_rows).strip().split("\n")
    assert lines[2] == "s2,w-a,0,5.00,"
