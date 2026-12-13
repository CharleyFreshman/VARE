import impl

def test_encode_decode_roundtrip():
    params = {'key': 'hello world', 'foo': 'bar'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'hello world'
    assert decoded['foo'] == 'bar'

def test_encode_special_chars():
    params = {'key': 'hello+world'}
    encoded = impl.encode_params(params)
    assert 'hello%2Bworld' in encoded

def test_decode_plus_as_space():
    encoded = 'key=hello+world'
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'hello world'