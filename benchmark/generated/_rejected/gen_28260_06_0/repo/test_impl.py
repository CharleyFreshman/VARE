import unittest
from impl import encode_params, decode_params

class TestParams(unittest.TestCase):
    def test_encode_decode_roundtrip(self):
        original = {'name': 'John Doe', 'city': 'New York'}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_decode_with_plus(self):
        encoded = 'name=John+Doe&city=New+York'
        decoded = decode_params(encoded)
        self.assertEqual(decoded['name'], 'John Doe')

if __name__ == '__main__':
    unittest.main()