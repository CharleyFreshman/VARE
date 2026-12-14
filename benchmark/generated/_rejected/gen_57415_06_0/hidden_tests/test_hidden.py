import unittest
from impl import encode_params, decode_params

class TestHidden(unittest.TestCase):
    def test_encode_space(self):
        params = {'key': 'hello world'}
        encoded = encode_params(params)
        self.assertIn('hello+world', encoded)

    def test_decode_multiple_same_key(self):
        result = decode_params('tag=python&tag=web')
        self.assertIn('tag', result)
        self.assertEqual(sorted(result['tag']), ['python', 'web'])

    def test_encode_empty_value(self):
        params = {'key': ''}
        encoded = encode_params(params)
        decoded = decode_params(encoded)
        self.assertEqual(decoded['key'], '')

    def test_decode_empty_string(self):
        result = decode_params('')
        self.assertEqual(result, {})
