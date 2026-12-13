import impl

def test_encode_decode_roundtrip():
    params = {'name': 'John Doe', 'age': '25', 'city': 'New York'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params, f'Expected {params}, got {decoded}'

def test_encode_special_chars():
    params = {'key': 'value&with=special'}
    encoded = impl.encode_params(params)
    assert 'value' in encoded and 'special' in encoded
    assert encoded == 'key=value%26with%3Dspecial'

def test_decode_encoded_ampersand():
    decoded = impl.decode_params('key=value%26test')
    assert decoded == {'key': 'value&test'}