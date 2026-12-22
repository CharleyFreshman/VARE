from impl import round_half_up


def test_half():
    assert round_half_up(2.5) == 3


def test_negative():
    assert round_half_up(-2.5) == -2


def test_down():
    assert round_half_up(2.4) == 2
