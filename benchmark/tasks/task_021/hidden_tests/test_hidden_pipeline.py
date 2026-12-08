import pytest

from parser import parse_rows
from validator import validate
from writer import dump


def test_invalid_number_reports_line():
    with pytest.raises(ValueError) as exc:
        parse_rows(["ok,1", "bad,x"])
    assert "2" in str(exc.value)


def test_line_number_counts_blank_lines():
    with pytest.raises(ValueError) as exc:
        parse_rows(["", "bad,x"])
    assert "2" in str(exc.value)


def test_duplicates_merged():
    rows = validate(parse_rows(["a,1", "a,2", "b,5"]))
    assert dump(rows) == "b=5\na=3"


def test_blank_lines_ignored():
    assert dump(validate(parse_rows(["", "a,1"]))) == "a=1"


def test_zero_quantity_rejected():
    with pytest.raises(ValueError):
        validate(parse_rows(["a,0"]))


def test_tie_sorted_by_name():
    rows = validate(parse_rows(["b,2", "a,2"]))
    assert dump(rows) == "a=2\nb=2"
