import unittest
from impl import merge_intervals

class TestHidden(unittest.TestCase):
    def test_multiple_adjacent(self):
        result = merge_intervals([[1, 2], [2, 3], [3, 4]])
        self.assertEqual(result, [[1, 4]])

    def test_complex_merge(self):
        result = merge_intervals([[1, 5], [2, 3], [6, 8], [7, 9]])
        self.assertEqual(result, [[1, 5], [6, 9]])

    def test_single_interval(self):
        result = merge_intervals([[5, 10]])
        self.assertEqual(result, [[5, 10]])

    def test_overlapping_at_end(self):
        result = merge_intervals([[1, 4], [2, 5], [6, 8]])
        self.assertEqual(result, [[1, 5], [6, 8]])

if __name__ == '__main__':
    unittest.main()