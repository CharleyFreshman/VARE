import impl

def test_negative_start():
    nums = [1, 2, 3, 4, 5]
    assert impl.sliding_window_sum(nums, 2, -1) == 3
    assert impl.sliding_window_sum(nums, 3, -10) == 15

def test_negative_k_avg():
    nums = [1, 2, 3]
    assert impl.sliding_window_avg(nums, -2, 0) == 0.0

def test_empty_window():
    nums = []
    assert impl.sliding_window_sum(nums, 3, 0) == 0
    assert impl.sliding_window_avg(nums, 2, 0) == 0.0

def test_start_beyond_length():
    nums = [1, 2, 3]
    assert impl.sliding_window_sum(nums, 2, 10) == 0
    assert impl.sliding_window_avg(nums, 2, 10) == 0.0