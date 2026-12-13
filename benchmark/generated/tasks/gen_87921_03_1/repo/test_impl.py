import unittest
from impl import CSVParser

class TestCSVParser(unittest.TestCase):
    def test_mixed_types(self):
        csv = 'a,b\n1,2\n3,4.5\n6.7,8'
        parser = CSVParser(csv)
        rows = parser.to_rows()
        self.assertEqual(rows, [[1, 2], [3, 4.5], [6.7, 8]])

    def test_string_values(self):
        csv = 'a,b\n1,2\n3,4\n5,6'
        parser = CSVParser(csv)
        rows = parser.to_rows()
        self.assertEqual(rows, [[1, 2], [3, 4], [5, 6]])

if __name__ == '__main__':
    unittest.main()