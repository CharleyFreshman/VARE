import unittest
from impl import encode_params, decode_params

class TestParams(unittest.TestCase):
    def test_encode_decode_basic(self):
        params = {'name': 'Alice', 'age': '30'}
        encoded = encode_params(params)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, params)

    def test_encode_special_chars(self):
        params = {'q': 'hello world', 'filter': 'a>b'}
        encoded = encode_params(params)
        decoded = decode_params(encoded)
        self.assertEqual(decoded['q'], 'hello world')
        self.assertEqual(decoded['filter'], 'a>b')

if __name__ == '__main__':
    unittest.main()