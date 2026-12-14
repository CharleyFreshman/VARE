import unittest
from impl import encode_params, decode_params

class TestImpl(unittest.TestCase):
    def test_encode_basic(self):
        result = encode_params({'key': 'value'})
        self.assertEqual(result, 'key=value')

    def test_decode_basic(self):
        result = decode_params('key=value')
        self.assertEqual(result, {'key': 'value'})

    def test_encode_multiple(self):
        result = encode_params({'a': '1', 'b': '2'})
        self.assertIn('a=1', result)
        self.assertIn('b=2', result)

    def test_decode_multiple(self):
        result = decode_params('a=1&b=2')
        self.assertEqual(result, {'a': '1', 'b': '2'})
