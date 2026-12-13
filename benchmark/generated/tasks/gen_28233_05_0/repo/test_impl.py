import unittest
from impl import sliding_window_sum

class TestSlidingWindowSum(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(sliding_window_sum([1, 2, 3, 4, 5], 3), [6, 9, 12])

    def test_window_size_one(self):
        self.assertEqual(sliding_window_sum([1, -2, 3], 1), [1, -2, 3])

    def test_negative_crossing(self):
        self.assertEqual(sliding_window_sum([-1, -2, 3, 4], 2), [-3, 1, 7])
