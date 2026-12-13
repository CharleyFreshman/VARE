import unittest
from impl import merge_intervals

class TestHidden(unittest.TestCase):
    def test_adjacent_intervals(self):
        result = merge_intervals([[1, 3], [3, 5]])
        self.assertEqual(result, [[1, 5]])

    def test_adjacent_multiple(self):
        result = merge_intervals([[1, 2], [2, 3], [3, 4]])
        self.assertEqual(result, [[1, 4]])

    def test_overlapping_adjacent_mixed(self):
        result = merge_intervals([[1, 3], [5, 7], [7, 9], [8, 10]])
        self.assertEqual(result, [[1, 3], [5, 10]])

    def test_unsorted_input(self):
        result = merge_intervals([[5, 7], [1, 3], [2, 4]])
        self.assertEqual(result, [[1, 4], [5, 7]])

    def test_contained_interval(self):
        result = merge_intervals([[1, 10], [3, 5]])
        self.assertEqual(result, [[1, 10]])

if __name__ == '__main__':
    unittest.main()