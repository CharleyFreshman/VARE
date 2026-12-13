import unittest
from impl import encode_params, decode_params

class TestParams(unittest.TestCase):
    def test_encode_none_value(self):
        self.assertEqual(encode_params({'key': None}), 'key=')
    
    def test_encode_false_value(self):
        self.assertEqual(encode_params({'flag': False}), 'flag=false')
    
    def test_decode_empty_value(self):
        self.assertEqual(decode_params('key='), {'key': ''})
    
    def test_decode_duplicate_keys(self):
        self.assertEqual(decode_params('a=1&a=2'), {'a': ['1', '2']})

if __name__ == '__main__':
    unittest.main()