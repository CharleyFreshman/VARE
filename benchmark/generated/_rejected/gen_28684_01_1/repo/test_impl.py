import pytest
from impl import merge_intervals

def test_merge_overlapping():
    intervals = [[1, 3], [2, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_merge_adjacent():
    intervals = [[1, 3], [3, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_merge_multiple():
    intervals = [[1, 3], [2, 4], [5, 7], [6, 8]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [5, 8]]

def test_no_merge_needed():
    intervals = [[1, 2], [5, 6]]
    result = merge_intervals(intervals)
    assert result == [[1, 2], [5, 6]]

def test_empty_input():
    result = merge_intervals([])
    assert result == []