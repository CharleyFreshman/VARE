import pytest
from impl import merge_intervals


def test_merge_basic_overlap():
    result = merge_intervals([[1, 3], [2, 4]])
    assert result == [[1, 4]]


def test_merge_contained():
    result = merge_intervals([[1, 5], [2, 3]])
    assert result == [[1, 5]]


def test_merge_adjacent():
    result = merge_intervals([[1, 2], [3, 4]])
    assert result == [[1, 2], [3, 4]]


def test_merge_multiple():
    result = merge_intervals([[1, 4], [2, 5], [7, 9]])
    assert result == [[1, 5], [7, 9]]


def test_empty_input():
    result = merge_intervals([])
    assert result == []