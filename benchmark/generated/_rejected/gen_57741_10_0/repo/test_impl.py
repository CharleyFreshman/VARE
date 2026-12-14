from impl import calculate_backoff

def test_backoff_basic():
    assert calculate_backoff(1) == 1
    assert calculate_backoff(2) == 2
    assert calculate_backoff(3) == 4

def test_backoff_with_custom_base():
    assert calculate_backoff(1, base=2) == 2
    assert calculate_backoff(2, base=2) == 4
    assert calculate_backoff(3, base=2) == 8