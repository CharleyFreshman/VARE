import pytest
from impl import parse_csv

def test_float_parsing():
    content = '1.5,2.0,3.14'
    result = parse_csv(content)
    assert result == [[1.5, 2.0, 3.14]]

def test_mixed_types():
    content = '1,hello,3.14\n5.5,world,2'
    result = parse_csv(content)
    assert result == [[1, 'hello', 3.14], [5.5, 'world', 2]]

def test_empty_input():
    content = ''
    result = parse_csv(content)
    assert result == []