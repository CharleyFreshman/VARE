from formatter import totals, render_csv
from payloads import load_rows


rows = [
    {"entry_id": "r1", "org": "t-a", "fee_cents": 2000, "memo": "ok"},
    {"entry_id": "r2", "org": "t-a", "fee_cents": 0, "memo": None},
]
payloads = load_rows(rows)


def test_csv_header_and_row_order():
    text = render_csv(payloads)
    lines = text.strip().split("\n")
    assert lines[0] == "entry_id,org,fee,memo"
    assert lines[1].startswith("r1,t-a,")
    assert lines[2].startswith("r2,t-a,")


def test_missing_note_is_empty_field():
    text = render_csv(payloads)
    assert text.strip().split("\n")[2] == "r2,t-a,0.00,"
