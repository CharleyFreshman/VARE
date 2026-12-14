import unittest
from impl import encode_params, decode_params

class TestHidden(unittest.TestCase):
    def test_decode_multiple_same_key(self):
        result = decode_params('a=1&a=2')
        self.assertEqual(result, {'a': '2'})

    def test_encode_empty_value(self):
        result = encode_params({'key': ''})
        self.assertEqual(result, 'key=')

    def test_decode_empty_value(self):
        result = decode_params('key=')
        self.assertEqual(result, {'key': ''})

    def test_encode_plus_sign(self):
        result = encode_params({'q': 'a+b'})
        self.assertEqual(result, 'q=a%2Bb')

    def test_decode_plus_sign(self):
        result = decode_params('q=a%2Bb')
        self.assertEqual(result, {'q': 'a+b'})

    def test_encode_slash(self):
        result = encode_params({'path': '/api/v1'})
        self.assertEqual(result, 'path=%2Fapi%2Fv1')

    def test_decode_slash(self):
        result = decode_params('path=%2Fapi%2Fv1')
        self.assertEqual(result, {'path': '/api/v1'})

    def test_encode_ampersand(self):
        result = encode_params({'data': 'a&b'})
        self.assertEqual(result, 'data=a%26b')

    def test_decode_ampersand(self):
        result = decode_params('data=a%26b')
        self.assertEqual(result, {'data': 'a&b'})

if __name__ == '__main__':
    unittest.main()