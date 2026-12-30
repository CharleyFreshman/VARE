from writer import rollup, to_csv_text
from expenses import parse_vouchers


rows = [
    {"voucher_id": "r1", "department": "t-a", "expense_cents": 2000, "detail": "ok"},
    {"voucher_id": "r2", "department": "t-a", "expense_cents": 0, "detail": None},
]
expenses = parse_vouchers(rows)


def test_csv_header_and_row_order():
    text = to_csv_text(expenses)
    lines = text.strip().split("\n")
    assert lines[0] == "voucher_id,department,charge,detail"
    assert lines[1].startswith("r1,t-a,")
    assert lines[2].startswith("r2,t-a,")


def test_missing_note_is_empty_field():
    text = to_csv_text(expenses)
    assert text.strip().split("\n")[2] == "r2,t-a,0.00,"
