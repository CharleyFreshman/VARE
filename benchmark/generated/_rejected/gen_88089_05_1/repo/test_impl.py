import unittest
from impl import sliding_window_sum

class TestSlidingWindowSum(unittest.TestCase):
    def test_basic_positive(self):
        result = sliding_window_sum([1, 3, -1, -3, 5, 3, 6, 7], 3)
        self.assertEqual(result, (15, 3))

    def test_all_negative(self):
        result = sliding_window_sum([-1, -2, -3, -4, -5], 2)
        self.assertEqual(result, (-3, 2))

if __name__ == '__main__':
    unittest.main()