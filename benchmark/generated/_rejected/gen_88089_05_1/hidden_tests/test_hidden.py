import unittest
from impl import sliding_window_sum

class TestHidden(unittest.TestCase):
    def test_window_equals_length(self):
        result = sliding_window_sum([1, 2, 3, 4, 5], 5)
        self.assertEqual(result, (15, 5))

    def test_single_element(self):
        result = sliding_window_sum([5], 1)
        self.assertEqual(result, (5, 1))

    def test_empty_array(self):
        result = sliding_window_sum([], 3)
        self.assertEqual(result, (0, 0))

    def test_k_larger_than_array(self):
        result = sliding_window_sum([1, 2], 5)
        self.assertEqual(result, (3, 2))

    def test_k_zero(self):
        result = sliding_window_sum([1, 2, 3], 0)
        self.assertEqual(result, (0, 0))

    def test_negative_k(self):
        result = sliding_window_sum([1, 2, 3], -1)
        self.assertEqual(result, (0, 0))

    def test_mixed_numbers(self):
        result = sliding_window_sum([-5, 10, -3, 8, -2], 2)
        self.assertEqual(result, (10, 2))
