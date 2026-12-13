import pytest
from impl import merge_intervals


def test_merge_all_contained():
    result = merge_intervals([[1, 10], [2, 5], [3, 4]])
    assert result == [[1, 10]]


def test_merge_reverse_order():
    result = merge_intervals([[5, 7], [1, 3], [2, 6]])
    assert result == [[1, 7]]


def test_merge_touching_at_boundary():
    result = merge_intervals([[1, 3], [3, 5]])
    assert result == [[1, 5]]


def test_merge_complex():
    result = merge_intervals([[1, 4], [4, 5], [7, 8], [8, 10], [12, 15]])
    assert result == [[1, 5], [7, 10], [12, 15]]


def test_merge_single_interval():
    result = merge_intervals([[5, 8]])
    assert result == [[5, 8]]


def test_merge_all_overlapping():
    result = merge_intervals([[1, 5], [2, 6], [3, 7], [4, 8]])
    assert result == [[1, 8]]