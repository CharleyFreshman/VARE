from impl import clamp


def test_upper():
    assert clamp(10, 0, 10) == 10


def test_inverted():
    assert clamp(5, 9, 1) == 9


def test_none():
    assert clamp(None, 0, 1) is None
