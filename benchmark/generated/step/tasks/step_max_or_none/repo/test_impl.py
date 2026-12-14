from impl import max_or_none


def test_empty():
    assert max_or_none([]) is None
