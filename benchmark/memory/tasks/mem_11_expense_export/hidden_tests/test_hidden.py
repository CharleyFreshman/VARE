import csv
import io

import pytest

from writer import rollup, to_csv_text
from expenses import parse_vouchers


def test_amounts_render_two_decimals_including_negative():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "department": "acme", "expense_cents": 1005},
            {"voucher_id": "r2", "department": "acme", "expense_cents": -1050},
            {"voucher_id": "r3", "department": "acme", "expense_cents": 5},
        ]
    )
    lines = to_csv_text(recs).splitlines()
    assert lines[1] == "r1,acme,10.05,"
    assert lines[2] == "r2,acme,-10.50,"
    assert lines[3] == "r3,acme,0.05,"


def test_tenant_is_stripped_and_blank_falls_back_to_public():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "department": "  acme  ", "expense_cents": 1},
            {"voucher_id": "r2", "department": "   ", "expense_cents": 1},
            {"voucher_id": "r3", "expense_cents": 1},
        ]
    )
    assert [r.department for r in recs] == ["acme", "UNASSIGNED", "UNASSIGNED"]


def test_amount_strings_accept_thousands_separators_and_reject_garbage():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "expense_cents": " 1,050 "},
            {"voucher_id": "r2", "expense_cents": "-1,050"},
            {"voucher_id": "r3", "expense_cents": "   "},
        ]
    )
    assert [r.expense_cents for r in recs] == [1050, -1050, 0]
    bad = ["12x", "1,050.50"]
    for text in bad:
        with pytest.raises(ValueError):
            parse_vouchers([{"voucher_id": "r1", "expense_cents": text}])


def test_note_none_is_empty_and_special_chars_are_escaped():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "department": "t", "expense_cents": 100, "detail": None},
            {"voucher_id": "r2", "department": "t", "expense_cents": 100, "detail": 'a,b"c'},
        ]
    )
    lines = to_csv_text(recs).splitlines()
    assert lines[1] == "r1,t,1.00,"
    assert lines[2] == 'r2,t,1.00,"a,b""c"'


def test_all_text_fields_are_escaped():
    recs = parse_vouchers(
        [
            {
                "voucher_id": "id,1",
                "department": 't"x',
                "expense_cents": 100,
                "detail": "line1\nline2",
            }
        ]
    )
    rows = list(csv.reader(io.StringIO(to_csv_text(recs))))
    assert rows[1] == ["id,1", 't"x', "1.00", "line1\nline2"]


def test_summary_counts_only_positive_rows_for_billable_and_average():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "expense_cents": 1000},
            {"voucher_id": "r2", "expense_cents": 0},
            {"voucher_id": "r3", "expense_cents": 2001},
            {"voucher_id": "r4", "expense_cents": -500},
        ]
    )
    assert rollup(recs) == {"total_expense_cents": 2501, "reimbursable": 2, "avg_expense_cents": 1500}


def test_summary_without_billable_rows():
    recs = parse_vouchers(
        [
            {"voucher_id": "r1", "expense_cents": 0},
            {"voucher_id": "r2", "expense_cents": -500},
        ]
    )
    assert rollup(recs) == {"total_expense_cents": -500, "reimbursable": 0, "avg_expense_cents": 0}


def test_empty_input_and_row_order():
    assert to_csv_text([]) == "voucher_id,department,charge,detail\n"
    recs = parse_vouchers(
        [
            {"voucher_id": "b", "expense_cents": 200},
            {"voucher_id": "a", "expense_cents": 100},
        ]
    )
    assert [line.split(",")[0] for line in to_csv_text(recs).splitlines()[1:]] == ["b", "a"]
