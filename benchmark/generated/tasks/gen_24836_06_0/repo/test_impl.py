import impl

def test_encode_params_basic():
    result = impl.encode_params({'a': '1', 'b': '2'})
    assert result == 'a=1&b=2'

def test_encode_params_none_value():
    result = impl.encode_params({'a': '1', 'b': None, 'c': '3'})
    assert result == 'a=1&c=3'

def test_decode_params_empty_value():
    result = impl.decode_params('a=1&b=&c=3')
    assert result == {'a': '1', 'b': None, 'c': '3'}

def test_roundtrip():
    original = {'key': 'value', 'num': '42'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original