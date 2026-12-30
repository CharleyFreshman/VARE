import csv
import io

import pytest

from formatter import totals, render_csv
from payloads import load_rows


def test_amounts_render_two_decimals_including_negative():
    recs = load_rows(
        [
            {"entry_id": "r1", "org": "acme", "fee_cents": 1005},
            {"entry_id": "r2", "org": "acme", "fee_cents": -1050},
            {"entry_id": "r3", "org": "acme", "fee_cents": 5},
        ]
    )
    lines = render_csv(recs).splitlines()
    assert lines[1] == "r1,acme,10.05,"
    assert lines[2] == "r2,acme,-10.50,"
    assert lines[3] == "r3,acme,0.05,"


def test_tenant_is_stripped_and_blank_falls_back_to_public():
    recs = load_rows(
        [
            {"entry_id": "r1", "org": "  acme  ", "fee_cents": 1},
            {"entry_id": "r2", "org": "   ", "fee_cents": 1},
            {"entry_id": "r3", "fee_cents": 1},
        ]
    )
    assert [r.org for r in recs] == ["acme", "INTERNAL", "INTERNAL"]


def test_amount_strings_accept_thousands_separators_and_reject_garbage():
    recs = load_rows(
        [
            {"entry_id": "r1", "fee_cents": " 1,050 "},
            {"entry_id": "r2", "fee_cents": "-1,050"},
            {"entry_id": "r3", "fee_cents": "   "},
        ]
    )
    assert [r.fee_cents for r in recs] == [1050, -1050, 0]
    bad = ["12x", "1,050.50"]
    for text in bad:
        with pytest.raises(ValueError):
            load_rows([{"entry_id": "r1", "fee_cents": text}])


def test_note_none_is_empty_and_special_chars_are_escaped():
    recs = load_rows(
        [
            {"entry_id": "r1", "org": "t", "fee_cents": 100, "memo": None},
            {"entry_id": "r2", "org": "t", "fee_cents": 100, "memo": 'a,b"c'},
        ]
    )
    lines = render_csv(recs).splitlines()
    assert lines[1] == "r1,t,1.00,"
    assert lines[2] == 'r2,t,1.00,"a,b""c"'


def test_all_text_fields_are_escaped():
    recs = load_rows(
        [
            {
                "entry_id": "id,1",
                "org": 't"x',
                "fee_cents": 100,
                "memo": "line1\nline2",
            }
        ]
    )
    rows = list(csv.reader(io.StringIO(render_csv(recs))))
    assert rows[1] == ["id,1", 't"x', "1.00", "line1\nline2"]


def test_summary_counts_only_positive_rows_for_billable_and_average():
    recs = load_rows(
        [
            {"entry_id": "r1", "fee_cents": 1000},
            {"entry_id": "r2", "fee_cents": 0},
            {"entry_id": "r3", "fee_cents": 2001},
            {"entry_id": "r4", "fee_cents": -500},
        ]
    )
    assert totals(recs) == {"total_fee_cents": 2501, "chargeable": 2, "avg_fee_cents": 1500}


def test_summary_without_billable_rows():
    recs = load_rows(
        [
            {"entry_id": "r1", "fee_cents": 0},
            {"entry_id": "r2", "fee_cents": -500},
        ]
    )
    assert totals(recs) == {"total_fee_cents": -500, "chargeable": 0, "avg_fee_cents": 0}


def test_empty_input_and_row_order():
    assert render_csv([]) == "entry_id,org,fee,memo\n"
    recs = load_rows(
        [
            {"entry_id": "b", "fee_cents": 200},
            {"entry_id": "a", "fee_cents": 100},
        ]
    )
    assert [line.split(",")[0] for line in render_csv(recs).splitlines()[1:]] == ["b", "a"]
