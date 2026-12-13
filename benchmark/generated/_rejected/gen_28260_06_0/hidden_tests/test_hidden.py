import unittest
from impl import encode_params, decode_params

class TestHidden(unittest.TestCase):
    def test_special_chars(self):
        original = {'key': 'value&with=special'}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_empty_value(self):
        original = {'key': ''}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_multiple_ampersands(self):
        original = {'a': 'x&y', 'b': 'z'}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_percent_encoding(self):
        original = {'key': 'value%20test'}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_unicode(self):
        original = {'name': '日本語'}
        encoded = encode_params(original)
        decoded = decode_params(encoded)
        self.assertEqual(decoded, original)

    def test_multiple_same_key(self):
        encoded = 'tag=python&tag=web'
        decoded = decode_params(encoded)
        self.assertIn('tag', decoded)

if __name__ == '__main__':
    unittest.main()