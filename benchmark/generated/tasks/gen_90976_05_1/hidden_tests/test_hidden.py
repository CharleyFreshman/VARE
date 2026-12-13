from impl import sliding_window_sum

def test_window_size_equals_length():
    result = sliding_window_sum([1, 2, 3], 3, 1)
    assert result == [6], f'Expected [6], got {result}'

def test_step_larger_than_one():
    result = sliding_window_sum([1, 2, 3, 4, 5], 2, 2)
    assert result == [3, 7], f'Expected [3, 7], got {result}'

def test_single_element_window():
    result = sliding_window_sum([1, 2, 3], 1, 1)
    assert result == [1, 2, 3], f'Expected [1, 2, 3], got {result}'

def test_empty_result():
    result = sliding_window_sum([1, 2], 3, 1)
    assert result == [], f'Expected [], got {result}'
