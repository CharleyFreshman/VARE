from impl import sliding_window_sum

def test_basic_sliding_window_sum():
    result = sliding_window_sum([1, 2, 3, 4, 5], 2, 1)
    assert result == [3, 5, 7, 9], f'Expected [3, 5, 7, 9], got {result}'
