from impl import paginate

def test_last_page():
    result, cursor = paginate(95, 10, 10)
    assert result == (90, 95)
    assert cursor is None

def test_exact_page():
    result, cursor = paginate(100, 10, 10)
    assert result == (90, 100)
    assert cursor is None

def test_single_item():
    result, cursor = paginate(1, 10, 1)
    assert result == (0, 1)
    assert cursor is None

def test_invalid_page_size():
    result, cursor = paginate(100, 0, 1)
    assert result == (0, 0)
    assert cursor is None

def test_negative_page_size():
    result, cursor = paginate(100, -5, 1)
    assert result == (0, 0)
    assert cursor is None

def test_page_zero():
    result, cursor = paginate(100, 10, 0)
    assert result == (0, 0)
    assert cursor is None