from csvmaker import stats, write_csv
from invoices import parse_lines


rows = [
    {"line_id": "r1", "company": "t-a", "cents": 2000, "comment": "ok"},
    {"line_id": "r2", "company": "t-a", "cents": 0, "comment": None},
]
invoices = parse_lines(rows)


def test_csv_header_and_row_order():
    text = write_csv(invoices)
    lines = text.strip().split("\n")
    assert lines[0] == "line_id,company,total,comment"
    assert lines[1].startswith("r1,t-a,")
    assert lines[2].startswith("r2,t-a,")


def test_missing_note_is_empty_field():
    text = write_csv(invoices)
    assert text.strip().split("\n")[2] == "r2,t-a,0.00,"
