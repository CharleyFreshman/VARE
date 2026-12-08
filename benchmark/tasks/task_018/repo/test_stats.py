from stats import mean, weighted_median


def test_mean():
    assert mean([1, 2, 3]) == 2


def test_weighted_median_uses_weights():
    assert weighted_median([1, 10], [3, 1]) == 1


def test_weighted_median_even_split():
    assert weighted_median([1, 2], [1, 1]) == 1
