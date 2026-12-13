import pytest
from impl import encode_params, decode_params

def test_encode_basic():
    result = encode_params({'key': 'value'})
    assert result == 'key=value'

def test_encode_with_spaces():
    result = encode_params({'key': 'hello world'})
    assert result == 'key=hello+world'

def test_decode_basic():
    result = decode_params('key=value')
    assert result == {'key': 'value'}

def test_decode_with_plus_sign():
    result = decode_params('key=value+with+plus')
    assert result == {'key': 'value with plus'}

def test_roundtrip():
    original = {'name': 'john doe', 'age': '25'}
    encoded = encode_params(original)
    decoded = decode_params(encoded)
    assert decoded == original