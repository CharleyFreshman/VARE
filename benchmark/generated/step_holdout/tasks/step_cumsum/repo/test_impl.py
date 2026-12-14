from impl import cumsum


def test_tail():
    assert cumsum([1, 2, 3]) == [1, 3, 6]
