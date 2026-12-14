from impl import percent_change


def test_up():
    assert percent_change(100, 110) == 10.0
