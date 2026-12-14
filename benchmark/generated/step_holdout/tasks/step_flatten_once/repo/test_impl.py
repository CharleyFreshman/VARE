from impl import flatten_once


def test_one_level():
    assert flatten_once([[1, [2]], 3]) == [1, [2], 3]
