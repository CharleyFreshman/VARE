import unittest
from impl import encode_params, decode_params

class TestHidden(unittest.TestCase):
    def test_encode_space(self):
        result = encode_params({'key': 'hello world'})
        self.assertIn('%20', result)
        self.assertNotIn('+', result)

    def test_decode_space(self):
        result = decode_params('key=hello%20world')
        self.assertEqual(result, {'key': 'hello world'})

    def test_decode_multiple_same_key(self):
        result = decode_params('key=python&key=web')
        self.assertEqual(result, {'key': ['python', 'web']})
