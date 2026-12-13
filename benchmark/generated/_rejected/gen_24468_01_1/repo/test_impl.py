import pytest
from impl import merge_intervals


def test_merge_basic_overlap():
    intervals = [[1, 3], [2, 4]]
    result = merge_intervals(intervals)
    assert result == [[1, 4]]


def test_merge_contained():
    intervals = [[1, 5], [2, 3]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]]


def test_merge_multiple():
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 6], [8, 10], [15, 18]]


def test_merge_no_overlap():
    intervals = [[1, 2], [3, 4], [5, 6]]
    result = merge_intervals(intervals)
    assert result == [[1, 2], [3, 4], [5, 6]]


def test_merge_empty():
    result = merge_intervals([])
    assert result == []