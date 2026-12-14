import unittest
from impl import calculate_backoff

class TestBackoff(unittest.TestCase):
    def test_first_retry(self):
        self.assertEqual(calculate_backoff(0), 1)

if __name__ == '__main__':
    unittest.main()
