from impl import retry_delay


def test_exp():
    assert retry_delay(2, 3) == 8
