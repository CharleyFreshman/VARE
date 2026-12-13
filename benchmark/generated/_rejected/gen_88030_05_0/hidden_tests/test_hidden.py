import unittest
from impl import sliding_window_sum

class TestHidden(unittest.TestCase):
    def test_single_element(self):
        result = sliding_window_sum([5], 1)
        self.assertEqual(result, (5, 0))

    def test_k_equals_length(self):
        result = sliding_window_sum([1, 2, 3], 3)
        self.assertEqual(result, (6, 0))

    def test_negative_at_start(self):
        result = sliding_window_sum([-10, 5, 4, 3, 2], 2)
        self.assertEqual(result, (12, 1))

    def test_all_negative_k3(self):
        result = sliding_window_sum([-1, -2, -3, -4, -5], 3)
        self.assertEqual(result, (-6, 0))

    def test_mixed_values(self):
        result = sliding_window_sum([2, -5, 3, -1, 4, -2, 1], 3)
        self.assertEqual(result, (6, 2))

if __name__ == '__main__':
    unittest.main()