import unittest
from impl import merge_intervals

class TestMergeIntervals(unittest.TestCase):
    def test_overlapping_intervals(self):
        result = merge_intervals([[1, 3], [2, 5]])
        self.assertEqual(result, [[1, 5]])

    def test_non_overlapping_intervals(self):
        result = merge_intervals([[1, 2], [5, 7]])
        self.assertEqual(result, [[1, 2], [5, 7]])

    def test_empty_input(self):
        result = merge_intervals([])
        self.assertEqual(result, [])

    def test_single_interval(self):
        result = merge_intervals([[3, 6]])
        self.assertEqual(result, [[3, 6]])

if __name__ == '__main__':
    unittest.main()