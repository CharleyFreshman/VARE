import pytest
from impl import merge_intervals

def test_merge_overlapping_intervals():
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 6], [8, 10], [15, 18]]

def test_merge_adjacent_intervals():
    intervals = [[1, 3], [3, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_merge_empty_input():
    assert merge_intervals([]) == []

def test_merge_single_interval():
    assert merge_intervals([[1, 5]]) == [[1, 5]]