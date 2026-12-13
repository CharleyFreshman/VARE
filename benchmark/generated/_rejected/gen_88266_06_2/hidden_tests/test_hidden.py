import pytest
from impl import encode_params, decode_params

def test_decode_multiple_plus():
    result = decode_params('key=+++')
    assert result == {'key': '   '}

def test_encode_special_chars():
    result = encode_params({'key': 'a&b=c'})
    assert 'key' in result

def test_decode_encoded_plus():
    result = decode_params('key=%2B')
    assert result == {'key': '+'}

def test_decode_mixed():
    result = decode_params('a=1+2&b=3%204')
    assert result == {'a': '1 2', 'b': '3 4'}

def test_empty_string():
    result = decode_params('')
    assert result == {}