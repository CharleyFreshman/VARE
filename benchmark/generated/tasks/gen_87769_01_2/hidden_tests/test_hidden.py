import pytest
from impl import merge_intervals


def test_empty_intervals():
    assert merge_intervals([]) == []


def test_single_interval():
    assert merge_intervals([[1, 5]]) == [[1, 5]]


def test_merge_multiple_adjacent():
    intervals = [[1, 2], [2, 3], [3, 4], [4, 5]]
    expected = [[1, 5]]
    assert merge_intervals(intervals) == expected


def test_merge_complex():
    intervals = [[1, 4], [4, 5], [7, 9], [8, 10], [10, 12]]
    expected = [[1, 5], [7, 12]]
    assert merge_intervals(intervals) == expected


def test_non_overlapping():
    intervals = [[1, 2], [5, 7], [10, 12]]
    expected = [[1, 2], [5, 7], [10, 12]]
    assert merge_intervals(intervals) == expected