import pytest
from impl import merge_intervals


def test_merge_adjacent():
    intervals = [[1, 2], [2, 3]]
    result = merge_intervals(intervals)
    assert result == [[1, 3]]


def test_merge_all_contained():
    intervals = [[1, 10], [2, 9], [3, 8]]
    result = merge_intervals(intervals)
    assert result == [[1, 10]]


def test_merge_complex():
    intervals = [[1, 4], [0, 2], [3, 5], [6, 8], [7, 9]]
    result = merge_intervals(intervals)
    assert result == [[0, 5], [6, 9]]


def test_merge_unsorted():
    intervals = [[10, 12], [1, 3], [2, 4], [11, 13]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [10, 13]]


def test_merge_single_point():
    intervals = [[5, 5]]
    result = merge_intervals(intervals)
    assert result == [[5, 5]]