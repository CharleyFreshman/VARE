import unittest
from impl import IntervalTree

class TestHidden(unittest.TestCase):
    def test_query_point_at_boundary(self):
        tree = IntervalTree()
        tree.insert(0, 10, 'x')
        tree.insert(5, 15, 'y')
        result = tree.query(0)
        self.assertEqual(result, ['x'])
        result = tree.query(10)
        self.assertIn('x', result)
        self.assertIn('y', result)

    def test_query_range_returns_all_overlapping(self):
        tree = IntervalTree()
        tree.insert(1, 3, 'a')
        tree.insert(4, 6, 'b')
        tree.insert(5, 7, 'c')
        tree.insert(8, 10, 'd')
        result = tree.query_range(2, 5)
        self.assertIn('a', result)
        self.assertIn('b', result)
        self.assertIn('c', result)
        self.assertNotIn('d', result)

    def test_query_empty_tree(self):
        tree = IntervalTree()
        self.assertEqual(tree.query(5), [])
        self.assertEqual(tree.query_range(1, 10), [])

    def test_query_single_interval(self):
        tree = IntervalTree()
        tree.insert(5, 10, 'single')
        result = tree.query(7)
        self.assertEqual(result, ['single'])
