import csv
import io

import pytest

from csvmaker import stats, write_csv
from invoices import parse_lines


def test_amounts_render_two_decimals_including_negative():
    recs = parse_lines(
        [
            {"line_id": "r1", "company": "acme", "cents": 1005},
            {"line_id": "r2", "company": "acme", "cents": -1050},
            {"line_id": "r3", "company": "acme", "cents": 5},
        ]
    )
    lines = write_csv(recs).splitlines()
    assert lines[1] == "r1,acme,10.05,"
    assert lines[2] == "r2,acme,-10.50,"
    assert lines[3] == "r3,acme,0.05,"


def test_tenant_is_stripped_and_blank_falls_back_to_public():
    recs = parse_lines(
        [
            {"line_id": "r1", "company": "  acme  ", "cents": 1},
            {"line_id": "r2", "company": "   ", "cents": 1},
            {"line_id": "r3", "cents": 1},
        ]
    )
    assert [r.company for r in recs] == ["acme", "GENERAL", "GENERAL"]


def test_amount_strings_accept_thousands_separators_and_reject_garbage():
    recs = parse_lines(
        [
            {"line_id": "r1", "cents": " 1,050 "},
            {"line_id": "r2", "cents": "-1,050"},
            {"line_id": "r3", "cents": "   "},
        ]
    )
    assert [r.cents for r in recs] == [1050, -1050, 0]
    bad = ["12x", "1,050.50"]
    for text in bad:
        with pytest.raises(ValueError):
            parse_lines([{"line_id": "r1", "cents": text}])


def test_note_none_is_empty_and_special_chars_are_escaped():
    recs = parse_lines(
        [
            {"line_id": "r1", "company": "t", "cents": 100, "comment": None},
            {"line_id": "r2", "company": "t", "cents": 100, "comment": 'a,b"c'},
        ]
    )
    lines = write_csv(recs).splitlines()
    assert lines[1] == "r1,t,1.00,"
    assert lines[2] == 'r2,t,1.00,"a,b""c"'


def test_all_text_fields_are_escaped():
    recs = parse_lines(
        [
            {
                "line_id": "id,1",
                "company": 't"x',
                "cents": 100,
                "comment": "line1\nline2",
            }
        ]
    )
    rows = list(csv.reader(io.StringIO(write_csv(recs))))
    assert rows[1] == ["id,1", 't"x', "1.00", "line1\nline2"]


def test_summary_counts_only_positive_rows_for_billable_and_average():
    recs = parse_lines(
        [
            {"line_id": "r1", "cents": 1000},
            {"line_id": "r2", "cents": 0},
            {"line_id": "r3", "cents": 2001},
            {"line_id": "r4", "cents": -500},
        ]
    )
    assert stats(recs) == {"sum_cents": 2501, "payable": 2, "mean_cents": 1500}


def test_summary_without_billable_rows():
    recs = parse_lines(
        [
            {"line_id": "r1", "cents": 0},
            {"line_id": "r2", "cents": -500},
        ]
    )
    assert stats(recs) == {"sum_cents": -500, "payable": 0, "mean_cents": 0}


def test_empty_input_and_row_order():
    assert write_csv([]) == "line_id,company,total,comment\n"
    recs = parse_lines(
        [
            {"line_id": "b", "cents": 200},
            {"line_id": "a", "cents": 100},
        ]
    )
    assert [line.split(",")[0] for line in write_csv(recs).splitlines()[1:]] == ["b", "a"]
