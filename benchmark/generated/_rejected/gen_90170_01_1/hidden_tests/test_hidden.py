import pytest
from impl import merge_intervals


def test_merge_reverse_order():
    intervals = [[10, 12], [1, 3], [5, 7]]
    result = merge_intervals(intervals)
    assert result == [[1, 3], [5, 7], [10, 12]]


def test_merge_multiple_contained():
    intervals = [[1, 10], [2, 5], [6, 8], [11, 15], [12, 14]]
    result = merge_intervals(intervals)
    assert result == [[1, 10], [11, 15]]


def test_merge_touching_at_endpoint():
    intervals = [[1, 5], [5, 10]]
    result = merge_intervals(intervals)
    assert result == [[1, 10]]


def test_merge_complex():
    intervals = [[1, 4], [4, 5], [7, 9], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 5], [7, 10], [15, 18]]


def test_merge_negative_numbers():
    intervals = [[-5, -1], [-3, 0], [2, 5]]
    result = merge_intervals(intervals)
    assert result == [[-5, 0], [2, 5]]


def test_merge_large_range():
    intervals = [[0, 100], [50, 150], [200, 300]]
    result = merge_intervals(intervals)
    assert result == [[0, 150], [200, 300]]