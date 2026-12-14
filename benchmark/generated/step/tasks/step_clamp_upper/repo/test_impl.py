from impl import clamp


def test_bound():
    assert clamp(10, 0, 10) == 10
