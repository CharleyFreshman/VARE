import pytest
from impl import merge_intervals

def test_merge_overlapping():
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 6], [8, 10], [15, 18]]

def test_merge_adjacent():
    intervals = [[1, 3], [4, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_merge_empty():
    assert merge_intervals([]) == []

def test_merge_single():
    assert merge_intervals([[1, 5]]) == [[1, 5]]