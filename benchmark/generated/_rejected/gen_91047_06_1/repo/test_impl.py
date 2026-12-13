import impl

def test_encode_decode_roundtrip():
    original = {'name': 'hello world', 'city': '北京', 'email': 'test@example.com'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original, f'Expected {original}, got {decoded}'

def test_encode_special_chars():
    original = {'key': 'a+b=c&d'}
    encoded = impl.encode_params(original)
    assert encoded['key'] == 'a%2Bb%3Dc%26d', f'Got {encoded}'

def test_decode_encoded_plus():
    encoded = {'key': 'a%20b'}
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'a b', f'Got {decoded}'