import unittest
from impl import SlidingWindow

class TestHidden(unittest.TestCase):
    def test_empty_window(self):
        sw = SlidingWindow(3)
        self.assertEqual(sw.average(), 0)
    
    def test_window_size_1_multiple_adds(self):
        sw = SlidingWindow(1)
        sw.add(10)
        sw.add(20)
        sw.add(30)
        self.assertEqual(sw.average(), 30)
    
    def test_window_size_5_full(self):
        sw = SlidingWindow(5)
        for i in range(1, 6):
            sw.add(i)
        self.assertAlmostEqual(sw.average(), 3.0)
    
    def test_window_size_5_partial(self):
        sw = SlidingWindow(5)
        sw.add(1)
        sw.add(2)
        self.assertAlmostEqual(sw.average(), 1.5)
    
    def test_window_size_2(self):
        sw = SlidingWindow(2)
        sw.add(4)
        sw.add(6)
        self.assertAlmostEqual(sw.average(), 5.0)

if __name__ == '__main__':
    unittest.main()