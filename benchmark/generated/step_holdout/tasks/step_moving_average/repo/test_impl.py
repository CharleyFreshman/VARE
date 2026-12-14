from impl import moving_average


def test_window():
    assert moving_average([1, 2, 3], 2) == [1.5, 2.5]
