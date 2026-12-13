import unittest
from impl import sliding_window_sum_dynamic

class TestSlidingWindowSum(unittest.TestCase):
    def test_basic_positive(self):
        nums = [1, 3, 5, 2, 4, 6]
        window_sizes = [3]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        expected = [(9, 3), (11, 3), (12, 3)]
        self.assertEqual(result, expected)

    def test_multiple_window_sizes(self):
        nums = [1, 2, 3, 4]
        window_sizes = [2, 3]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        expected = [(3, 2), (5, 2), (7, 2), (6, 3), (9, 3)]
        self.assertEqual(result, expected)

    def test_empty_input(self):
        result = sliding_window_sum_dynamic([], [2])
        self.assertEqual(result, [])

    def test_window_larger_than_array(self):
        nums = [1, 2]
        window_sizes = [3]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        self.assertEqual(result, [])