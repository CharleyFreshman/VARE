import pytest
from impl import parse_csv

def test_single_row_float():
    content = '1.5,2.0,3.14'
    result = parse_csv(content)
    assert len(result) == 1
    assert result[0] == [1.5, 2.0, 3.14]

def test_multiple_rows():
    content = '1,2,3\n4,5,6'
    result = parse_csv(content)
    assert len(result) == 2
    assert result[0] == [1, 2, 3]
    assert result[1] == [4, 5, 6]

def test_whitespace_handling():
    content = '  1  ,  2.5  ,  hello  '
    result = parse_csv(content)
    assert result == [[1, 2.5, 'hello']]

def test_negative_numbers():
    content = '-1.5,-2,3'
    result = parse_csv(content)
    assert result == [[-1.5, -2, 3]]

def test_integer_in_float_form():
    content = '2.0,3.0'
    result = parse_csv(content)
    assert result == [[2.0, 3.0]]