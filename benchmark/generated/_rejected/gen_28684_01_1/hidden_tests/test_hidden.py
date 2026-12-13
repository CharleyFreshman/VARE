import pytest
from impl import merge_intervals

def test_adjacent_chain():
    intervals = [[1, 2], [2, 3], [3, 4], [4, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_overlapping_with_adjacent():
    intervals = [[1, 3], [3, 5], [4, 6]]
    result = merge_intervals(intervals)
    assert result == [[1, 6]]

def test_unsorted_input():
    intervals = [[5, 7], [1, 3], [3, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 7]]

def test_single_interval():
    intervals = [[1, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]

def test_all_adjacent():
    intervals = [[1, 2], [2, 3], [3, 4]]
    result = merge_intervals(intervals)
    assert result == [[1, 4]]