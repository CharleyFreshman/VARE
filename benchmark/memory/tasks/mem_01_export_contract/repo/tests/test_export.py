from export import summary, to_csv
from records import parse_rows


rows = [
    {"record_id": "r1", "tenant": "t-a", "amount_cents": 2000, "note": "ok"},
    {"record_id": "r2", "tenant": "t-a", "amount_cents": 0, "note": None},
]
records = parse_rows(rows)


def test_csv_header_and_row_order():
    text = to_csv(records)
    lines = text.strip().split("\n")
    assert lines[0] == "record_id,tenant,amount,note"
    assert lines[1].startswith("r1,t-a,")
    assert lines[2].startswith("r2,t-a,")


def test_missing_note_is_empty_field():
    text = to_csv(records)
    assert text.strip().split("\n")[2] == "r2,t-a,0.00,"
