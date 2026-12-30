from manifest import read_lines
from sheet import to_sheet

rows = [
    {"item_code": "s1", "depot": "w-a", "cartons": 2, "cost_cents": 1000, "remark": "ok"},
    {"item_code": "s2", "depot": "w-a", "cartons": 0, "cost_cents": 500, "remark": None},
]
manifest = read_lines(rows)


def test_csv_header_and_row_order():
    lines = to_sheet(manifest).strip().split("\n")
    assert lines[0] == "item_code,depot,cartons,price,remark"
    assert lines[1] == "s1,w-a,2,10.00,ok"
    assert lines[2].startswith("s2,w-a,0,")


def test_missing_note_is_empty_field():
    lines = to_sheet(manifest).strip().split("\n")
    assert lines[2] == "s2,w-a,0,5.00,"
