import unittest
from impl import IntervalTree

class TestIntervalTree(unittest.TestCase):
    def test_find_overlapping(self):
        intervals = [(1, 5), (3, 7), (6, 10)]
        tree = IntervalTree(intervals)
        result = tree.findOverlapping(5)
        self.assertIn((1, 5), result)
        self.assertIn((3, 7), result)

if __name__ == '__main__':
    unittest.main()