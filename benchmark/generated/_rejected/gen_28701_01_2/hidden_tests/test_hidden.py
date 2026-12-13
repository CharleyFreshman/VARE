import pytest
from impl import merge_intervals


def test_merge_disjoint_intervals():
    intervals = [[1, 2], [5, 7], [10, 12]]
    result = merge_intervals(intervals)
    assert result == [[1, 2], [5, 7], [10, 12]]


def test_merge_unsorted_input():
    intervals = [[10, 12], [1, 3], [2, 5], [8, 10]]
    result = merge_intervals(intervals)
    assert result == [[1, 5], [8, 12]]


def test_merge_nested_intervals():
    intervals = [[1, 10], [2, 5], [3, 4]]
    result = merge_intervals(intervals)
    assert result == [[1, 10]]


def test_merge_touching_at_end():
    intervals = [[1, 5], [5, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]


def test_merge_multiple_adjacent_groups():
    intervals = [[1, 2], [3, 4], [5, 6]]
    result = merge_intervals(intervals)
    assert result == [[1, 2], [3, 4], [5, 6]]


def test_merge_with_zero_length_interval():
    intervals = [[1, 3], [0, 0], [3, 5]]
    result = merge_intervals(intervals)
    assert result == [[0, 5]]