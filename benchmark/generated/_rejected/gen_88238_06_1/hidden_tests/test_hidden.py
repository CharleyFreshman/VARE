import impl

def test_encode_space():
    params = {'q': 'hello world'}
    encoded = impl.encode_params(params)
    assert encoded == 'q=hello%20world'

def test_decode_plus_sign():
    decoded = impl.decode_params('key=value+with+spaces')
    assert decoded == {'key': 'value with spaces'}

def test_encode_empty_value():
    params = {'key': ''}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params

def test_encode_unicode():
    params = {'name': '中文'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params

def test_encode_multiple_special():
    params = {'filter': 'a=b&c=d'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params

def test_decode_empty_string():
    decoded = impl.decode_params('')
    assert decoded == {}

def test_encode_plus_in_value():
    params = {'key': 'a+b'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == {'key': 'a+b'}