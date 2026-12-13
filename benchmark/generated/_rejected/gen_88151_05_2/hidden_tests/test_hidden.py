import unittest
from impl import sliding_window_sum_dynamic

class TestHidden(unittest.TestCase):
    def test_single_element(self):
        nums = [5]
        window_sizes = [1]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        expected = [(5, 1)]
        self.assertEqual(result, expected)

    def test_zero_window_size(self):
        nums = [1, 2, 3]
        window_sizes = [0]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        self.assertEqual(result, [])

    def test_negative_numbers(self):
        nums = [-1, -2, -3, -4]
        window_sizes = [2]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        expected = [(-3, 2), (-5, 2), (-7, 2)]
        self.assertEqual(result, expected)

    def test_large_window_size(self):
        nums = [1, 2, 3]
        window_sizes = [10]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        self.assertEqual(result, [])

    def test_mixed_numbers(self):
        nums = [1, -2, 3, -4, 5]
        window_sizes = [2]
        result = sliding_window_sum_dynamic(nums, window_sizes)
        expected = [(-1, 2), (1, 2), (-1, 2), (1, 2)]
        self.assertEqual(result, expected)

    def test_empty_window_sizes(self):
        nums = [1, 2, 3]
        window_sizes = []
        result = sliding_window_sum_dynamic(nums, window_sizes)
        self.assertEqual(result, [])