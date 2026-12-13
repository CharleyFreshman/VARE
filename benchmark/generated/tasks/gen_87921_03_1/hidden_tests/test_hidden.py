import unittest
from impl import CSVParser

class TestHidden(unittest.TestCase):
    def test_empty_csv(self):
        csv = 'a,b,c'
        parser = CSVParser(csv)
        self.assertEqual(parser.to_rows(), [])

    def test_single_row(self):
        csv = 'x,y\n10,20'
        parser = CSVParser(csv)
        self.assertEqual(parser.to_rows(), [[10, 20]])

    def test_string_column(self):
        csv = 'name,value\nhello,100\nworld,200'
        parser = CSVParser(csv)
        rows = parser.to_rows()
        self.assertEqual(rows, [['hello', 100], ['world', 200]])

    def test_all_floats(self):
        csv = 'a,b\n1.1,2.2\n3.3,4.4'
        parser = CSVParser(csv)
        rows = parser.to_rows()
        self.assertEqual(rows, [[1.1, 2.2], [3.3, 4.4]])

    def test_mixed_int_float(self):
        csv = 'col\n1\n2.5\n3'  
        parser = CSVParser(csv)
        rows = parser.to_rows()
        self.assertEqual(rows, [[1.0], [2.5], [3.0]])

if __name__ == '__main__':
    unittest.main()