import pytest

from stats import weighted_median


def test_zero_weight_skipped():
    assert weighted_median([1, 2, 3], [0, 0, 5]) == 3


def test_unsorted_values():
    assert weighted_median([10, 1, 5], [1, 4, 1]) == 1


def test_negative_weight_rejected():
    with pytest.raises(ValueError):
        weighted_median([1, 2], [1, -1])


def test_length_mismatch_rejected():
    with pytest.raises(ValueError):
        weighted_median([1], [1, 2])


def test_empty_rejected():
    with pytest.raises(ValueError):
        weighted_median([], [])


def test_all_zero_weight_rejected():
    with pytest.raises(ValueError):
        weighted_median([1, 2], [0, 0])
