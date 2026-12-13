import pytest
from impl import merge_intervals


def test_merge_overlapping_intervals():
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    expected = [[1, 6], [8, 10], [15, 18]]
    assert merge_intervals(intervals) == expected


def test_merge_adjacent_intervals():
    intervals = [[1, 3], [3, 5]]
    expected = [[1, 5]]
    assert merge_intervals(intervals) == expected