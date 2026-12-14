from impl import get_or


def test_missing():
    assert get_or({}, 'k', 7) == 7
