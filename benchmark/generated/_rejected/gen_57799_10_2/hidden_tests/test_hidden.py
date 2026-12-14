import unittest
from impl import calculate_backoff

class TestHiddenBackoff(unittest.TestCase):
    def test_multiple_retries(self):
        self.assertEqual(calculate_backoff(1), 2)
        self.assertEqual(calculate_backoff(2), 4)
        self.assertEqual(calculate_backoff(3), 8)
        self.assertEqual(calculate_backoff(5), 32)

if __name__ == '__main__':
    unittest.main()
