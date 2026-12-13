import unittest
from impl import merge_intervals

class TestMergeIntervals(unittest.TestCase):
    def test_basic_merge(self):
        result = merge_intervals([[1, 3], [2, 4]])
        self.assertEqual(result, [[1, 4]])

    def test_non_overlapping(self):
        result = merge_intervals([[1, 2], [3, 4]])
        self.assertEqual(result, [[1, 2], [3, 4]])

    def test_adjacent_intervals(self):
        result = merge_intervals([[1, 2], [2, 3]])
        self.assertEqual(result, [[1, 3]])

    def test_empty_input(self):
        result = merge_intervals([])
        self.assertEqual(result, [])

    def test_single_interval(self):
        result = merge_intervals([[5, 10]])
        self.assertEqual(result, [[5, 10]])

if __name__ == '__main__':
    unittest.main()