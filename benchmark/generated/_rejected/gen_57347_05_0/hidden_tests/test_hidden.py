import unittest
from impl import SlidingWindowStats

class TestHidden(unittest.TestCase):
    def test_empty_window(self):
        sw = SlidingWindowStats(3)
        self.assertEqual(sw.mean(), 0)

    def test_window_size_one(self):
        sw = SlidingWindowStats(1)
        sw.add(5)
        sw.add(10)
        self.assertEqual(sw.mean(), 10)

    def test_negative_values(self):
        sw = SlidingWindowStats(3)
        sw.add(-1)
        sw.add(-2)
        sw.add(-3)
        self.assertAlmostEqual(sw.mean(), -2.0)

    def test_mixed_values(self):
        sw = SlidingWindowStats(3)
        sw.add(-1)
        sw.add(0)
        sw.add(1)
        self.assertAlmostEqual(sw.mean(), 0.0)

    def test_get_window(self):
        sw = SlidingWindowStats(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        sw.add(4)
        self.assertEqual(sw.get_window(), [2, 3, 4])

    def test_window_exact_fit(self):
        sw = SlidingWindowStats(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        self.assertEqual(sw.get_window(), [1, 2, 3])
