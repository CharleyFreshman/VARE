import impl

def test_basic_sliding_window_sum():
    nums = [1, 2, 3, 4, 5]
    assert impl.sliding_window_sum(nums, 3, 0) == 6
    assert impl.sliding_window_sum(nums, 2, 1) == 9

def test_negative_k():
    nums = [1, 2, 3]
    assert impl.sliding_window_sum(nums, -1, 0) == 0

if __name__ == "__main__":
    test_basic_sliding_window_sum()
    test_negative_k()