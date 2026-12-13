import pytest
from impl import merge_intervals


def test_merge_overlapping_intervals():
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 6], [8, 10], [15, 18]]


def test_merge_adjacent_intervals():
    intervals = [[1, 3], [3, 5], [5, 7]]
    result = merge_intervals(intervals)
    assert result == [[1, 7]]


def test_merge_empty_input():
    result = merge_intervals([])
    assert result == []


def test_merge_single_interval():
    result = merge_intervals([[1, 5]])
    assert result == [[1, 5]]