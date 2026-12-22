from impl import stable_unique


def test_order():
    assert stable_unique([3, 1, 3, 2]) == [3, 1, 2]


def test_unhashable():
    assert stable_unique([[1], [1], [2]]) == [[1], [2]]
