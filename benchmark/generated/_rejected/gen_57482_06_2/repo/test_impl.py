import unittest
from impl import encode_params, decode_params

class TestImpl(unittest.TestCase):
    def test_encode_basic(self):
        result = encode_params({'key': 'value'})
        self.assertEqual(result, 'key=value')

    def test_encode_multiple(self):
        result = encode_params({'a': '1', 'b': '2'})
        self.assertEqual(result, 'a=1&b=2')

    def test_decode_basic(self):
        result = decode_params('key=value')
        self.assertEqual(result, {'key': 'value'})

    def test_decode_multiple(self):
        result = decode_params('a=1&b=2')
        self.assertEqual(result, {'a': '1', 'b': '2'})

    def test_encode_special_chars(self):
        result = encode_params({'q': 'hello world'})
        self.assertEqual(result, 'q=hello%20world')

    def test_decode_special_chars(self):
        result = decode_params('q=hello%20world')
        self.assertEqual(result, {'q': 'hello world'})

if __name__ == '__main__':
    unittest.main()