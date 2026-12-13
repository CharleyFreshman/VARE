import unittest
from impl import sliding_window_sum

class TestHidden(unittest.TestCase):
    def test_single_element(self):
        self.assertEqual(sliding_window_sum([5], 1), [5])

    def test_window_equals_length(self):
        self.assertEqual(sliding_window_sum([1, 2, 3], 3), [6])

    def test_empty_input(self):
        self.assertEqual(sliding_window_sum([], 2), [])

    def test_window_larger_than_array(self):
        self.assertEqual(sliding_window_sum([1, 2], 5), [])

    def test_zero_window(self):
        self.assertEqual(sliding_window_sum([1, 2, 3], 0), [])

    def test_negative_window(self):
        self.assertEqual(sliding_window_sum([1, 2, 3], -1), [])

    def test_all_negative(self):
        self.assertEqual(sliding_window_sum([-5, -4, -3, -2], 2), [-9, -7, -5])
