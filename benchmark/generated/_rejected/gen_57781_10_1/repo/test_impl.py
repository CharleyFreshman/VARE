def test_backoff_basic():
    from impl import calculate_backoff
    assert calculate_backoff(1) == 2
    assert calculate_backoff(2) == 4
    assert calculate_backoff(3) == 8
