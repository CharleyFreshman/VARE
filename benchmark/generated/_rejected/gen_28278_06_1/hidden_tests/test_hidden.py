import unittest
from impl import encode_params, decode_params

class TestHidden(unittest.TestCase):
    def test_encode_multiple_params(self):
        self.assertEqual(encode_params({'a': 1, 'b': 2}), 'a=1&b=2')
    
    def test_encode_special_chars(self):
        self.assertEqual(encode_params({'q': 'hello world'}), 'q=hello world')
    
    def test_decode_single_key_no_value(self):
        self.assertEqual(decode_params('key'), {'key': None})
    
    def test_decode_multiple_duplicate_keys(self):
        self.assertEqual(decode_params('x=1&x=2&x=3'), {'x': ['1', '2', '3']})
    
    def test_encode_empty_dict(self):
        self.assertEqual(encode_params({}), '')
    
    def test_decode_empty_string(self):
        self.assertEqual(decode_params(''), {})
    
    def test_decode_true_value(self):
        self.assertEqual(decode_params('enabled=true'), {'enabled': 'true'})
    
    def test_encode_true_value(self):
        self.assertEqual(encode_params({'enabled': True}), 'enabled=true')

if __name__ == '__main__':
    unittest.main()