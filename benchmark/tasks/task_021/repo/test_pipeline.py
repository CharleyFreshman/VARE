import pytest

from parser import parse_rows
from validator import validate
from writer import dump


def test_end_to_end():
    rows = parse_rows(["apple,3", "banana,1"])
    assert dump(validate(rows)) == "apple=3\nbanana=1"


def test_negative_rejected():
    with pytest.raises(ValueError):
        validate(parse_rows(["apple,-1"]))


def test_over_limit_rejected():
    with pytest.raises(ValueError):
        validate(parse_rows(["apple,101"]))
