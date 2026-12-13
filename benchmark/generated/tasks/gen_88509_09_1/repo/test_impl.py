import unittest
from impl import round_amount

class TestRoundAmount(unittest.TestCase):
    def test_basic_rounding(self):
        self.assertEqual(round_amount(1.4), 1.0)
        self.assertEqual(round_amount(1.6), 2.0)
    
    def test_half_up_rounding(self):
        self.assertEqual(round_amount(2.5), 3.0)
        self.assertEqual(round_amount(3.5), 4.0)

if __name__ == '__main__':
    unittest.main()