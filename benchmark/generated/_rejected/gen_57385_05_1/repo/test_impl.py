import unittest
from impl import SlidingWindow

class TestSlidingWindow(unittest.TestCase):
    def test_window_size_3(self):
        sw = SlidingWindow(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        self.assertAlmostEqual(sw.average(), 2.0)
    
    def test_window_size_1(self):
        sw = SlidingWindow(1)
        sw.add(5)
        self.assertAlmostEqual(sw.average(), 5.0)
    
    def test_window_overflow(self):
        sw = SlidingWindow(2)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        self.assertAlmostEqual(sw.average(), 2.5)

if __name__ == '__main__':
    unittest.main()