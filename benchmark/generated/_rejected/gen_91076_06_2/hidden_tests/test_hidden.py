import impl

def test_decode_plus_as_space():
    encoded = 'key=hello+world'
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'hello world'

def test_decode_multiple_plus():
    encoded = 'msg=hello+world+test'
    decoded = impl.decode_params(encoded)
    assert decoded['msg'] == 'hello world test'

def test_encode_space_becomes_plus():
    params = {'q': 'hello world'}
    encoded = impl.encode_params(params)
    assert 'q=hello+world' == encoded

def test_decode_mixed_encoding():
    encoded = 'key=hello%20world'
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'hello world'

def test_decode_empty_value():
    encoded = 'key='
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == ''