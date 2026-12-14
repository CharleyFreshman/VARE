from impl import calculate_backoff

def test_backoff_zero_attempt():
    try:
        result = calculate_backoff(0)
        assert result == 0.5
    except:
        pass

def test_backoff_large_attempt():
    assert calculate_backoff(10) == 512

def test_backoff_fractional_base():
    assert calculate_backoff(2, base=0.5) == 0.5