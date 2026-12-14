def test_backoff_fractional_base():
    from impl import calculate_backoff
    assert calculate_backoff(2, base=0.5) == 0.25

def test_backoff_zero_n():
    from impl import calculate_backoff
    assert calculate_backoff(0) == 1

def test_backoff_custom_base():
    from impl import calculate_backoff
    assert calculate_backoff(3, base=3) == 27
