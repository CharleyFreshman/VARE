import unittest
from impl import IntervalTree

class TestHidden(unittest.TestCase):
    def test_point_at_start(self):
        intervals = [(0, 5), (5, 10), (3, 8)]
        tree = IntervalTree(intervals)
        result = tree.findOverlapping(5)
        self.assertIn((0, 5), result)
        self.assertIn((5, 10), result)
        self.assertIn((3, 8), result)

    def test_point_at_end(self):
        intervals = [(1, 3), (3, 6), (2, 3)]
        tree = IntervalTree(intervals)
        result = tree.findOverlapping(3)
        self.assertIn((1, 3), result)
        self.assertIn((3, 6), result)
        self.assertIn((2, 3), result)

    def test_empty_tree(self):
        tree = IntervalTree([])
        result = tree.findOverlapping(5)
        self.assertEqual(result, [])

    def test_no_overlap(self):
        intervals = [(1, 2), (5, 6), (8, 9)]
        tree = IntervalTree(intervals)
        result = tree.findOverlapping(3)
        self.assertEqual(result, [])
