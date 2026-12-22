from impl import prefix_sums


def test_tail():
    assert prefix_sums([1, 2, 3]) == [1, 3, 6]
