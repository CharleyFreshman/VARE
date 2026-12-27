import csv
import io

import pytest

from export import summary, to_csv
from records import parse_rows


def test_amounts_render_two_decimals_including_negative():
    recs = parse_rows(
        [
            {"record_id": "r1", "tenant": "acme", "amount_cents": 1005},
            {"record_id": "r2", "tenant": "acme", "amount_cents": -1050},
            {"record_id": "r3", "tenant": "acme", "amount_cents": 5},
        ]
    )
    lines = to_csv(recs).splitlines()
    assert lines[1] == "r1,acme,10.05,"
    assert lines[2] == "r2,acme,-10.50,"
    assert lines[3] == "r3,acme,0.05,"


def test_tenant_is_stripped_and_blank_falls_back_to_public():
    recs = parse_rows(
        [
            {"record_id": "r1", "tenant": "  acme  ", "amount_cents": 1},
            {"record_id": "r2", "tenant": "   ", "amount_cents": 1},
            {"record_id": "r3", "amount_cents": 1},
        ]
    )
    assert [r.tenant for r in recs] == ["acme", "PUBLIC", "PUBLIC"]


def test_amount_strings_accept_thousands_separators_and_reject_garbage():
    recs = parse_rows(
        [
            {"record_id": "r1", "amount_cents": " 1,050 "},
            {"record_id": "r2", "amount_cents": "-1,050"},
            {"record_id": "r3", "amount_cents": "   "},
        ]
    )
    assert [r.amount_cents for r in recs] == [1050, -1050, 0]
    bad = ["12x", "1,050.50"]
    for text in bad:
        with pytest.raises(ValueError):
            parse_rows([{"record_id": "r1", "amount_cents": text}])


def test_note_none_is_empty_and_special_chars_are_escaped():
    recs = parse_rows(
        [
            {"record_id": "r1", "tenant": "t", "amount_cents": 100, "note": None},
            {"record_id": "r2", "tenant": "t", "amount_cents": 100, "note": 'a,b"c'},
        ]
    )
    lines = to_csv(recs).splitlines()
    assert lines[1] == "r1,t,1.00,"
    assert lines[2] == 'r2,t,1.00,"a,b""c"'


def test_all_text_fields_are_escaped():
    recs = parse_rows(
        [
            {
                "record_id": "id,1",
                "tenant": 't"x',
                "amount_cents": 100,
                "note": "line1\nline2",
            }
        ]
    )
    rows = list(csv.reader(io.StringIO(to_csv(recs))))
    assert rows[1] == ["id,1", 't"x', "1.00", "line1\nline2"]


def test_summary_counts_only_positive_rows_for_billable_and_average():
    recs = parse_rows(
        [
            {"record_id": "r1", "amount_cents": 1000},
            {"record_id": "r2", "amount_cents": 0},
            {"record_id": "r3", "amount_cents": 2001},
            {"record_id": "r4", "amount_cents": -500},
        ]
    )
    assert summary(recs) == {"total_cents": 2501, "billable": 2, "avg_cents": 1500}


def test_summary_without_billable_rows():
    recs = parse_rows(
        [
            {"record_id": "r1", "amount_cents": 0},
            {"record_id": "r2", "amount_cents": -500},
        ]
    )
    assert summary(recs) == {"total_cents": -500, "billable": 0, "avg_cents": 0}


def test_empty_input_and_row_order():
    assert to_csv([]) == "record_id,tenant,amount,note\n"
    recs = parse_rows(
        [
            {"record_id": "b", "amount_cents": 200},
            {"record_id": "a", "amount_cents": 100},
        ]
    )
    assert [line.split(",")[0] for line in to_csv(recs).splitlines()[1:]] == ["b", "a"]
