from impl import paginate


def test_first():
    assert paginate(25, 1, 10) == (0, 10)


def test_last():
    assert paginate(25, 3, 10) == (20, 25)


def test_overflow():
    assert paginate(25, 99, 10) == (25, 25)


def test_size_floor():
    assert paginate(5, 1, 0) == (0, 1)
