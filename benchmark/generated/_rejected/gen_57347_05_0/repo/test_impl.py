import unittest
from impl import SlidingWindowStats

class TestSlidingWindow(unittest.TestCase):
    def test_mean_basic(self):
        sw = SlidingWindowStats(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        self.assertAlmostEqual(sw.mean(), 2.0)

    def test_mean_with_overflow(self):
        sw = SlidingWindowStats(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        sw.add(4)
        self.assertAlmostEqual(sw.mean(), 3.0)

if __name__ == '__main__':
    unittest.main()