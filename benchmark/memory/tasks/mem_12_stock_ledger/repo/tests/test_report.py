from inventory import parse_stock
from statement import write_statement

rows = [
    {"part_no": "s1", "site": "w-a", "stock": 2, "unit_cents": 1000, "label": "ok"},
    {"part_no": "s2", "site": "w-a", "stock": 0, "unit_cents": 500, "label": None},
]
inventory = parse_stock(rows)


def test_csv_header_and_row_order():
    lines = write_statement(inventory).strip().split("\n")
    assert lines[0] == "part_no,site,stock,price,label"
    assert lines[1] == "s1,w-a,2,10.00,ok"
    assert lines[2].startswith("s2,w-a,0,")


def test_missing_note_is_empty_field():
    lines = write_statement(inventory).strip().split("\n")
    assert lines[2] == "s2,w-a,0,5.00,"
