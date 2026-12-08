import pytest

from intervals import merge


def test_touching_ranges_merged():
    assert merge([(1, 2), (2, 3)]) == [(1, 3)]


def test_contained_range():
    assert merge([(1, 10), (3, 4)]) == [(1, 10)]


def test_gap_kept():
    assert merge([(1, 2), (2.5, 3)]) == [(1, 2), (2.5, 3)]


def test_unsorted_with_containment():
    assert merge([(8, 10), (1, 9), (2, 3)]) == [(1, 10)]


def test_invalid_range_rejected():
    with pytest.raises(ValueError):
        merge([(3, 1)])


def test_invalid_shape_rejected():
    with pytest.raises(ValueError):
        merge([(1, 2, 3)])
