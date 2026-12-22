from impl import get_or


def test_missing():
    assert get_or({}, 'k', 7) == 7


def test_none_value():
    assert get_or({'k': None}, 'k', 7) == 7


def test_nested():
    assert get_or({'a': {'b': 1}}, 'a.b', 0) == 1
