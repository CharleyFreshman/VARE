import impl

def test_encode_params_all_none():
    result = impl.encode_params({'a': None, 'b': None})
    assert result == ''

def test_encode_params_special_chars():
    result = impl.encode_params({'key': 'hello world', 'foo': 'a=b&c'})
    assert 'key=hello+world' in result or 'key=hello%20world' in result
    assert 'foo=a%3Db%26c' in result

def test_decode_params_no_value():
    result = impl.decode_params('key')
    assert result == {'key': None}

def test_decode_params_empty_string():
    result = impl.decode_params('')
    assert result == {}

def test_decode_params_special_chars():
    result = impl.decode_params('name%20test=hello%20world')
    assert result == {'name test': 'hello world'}

def test_roundtrip_with_none():
    original = {'a': '1', 'b': None, 'c': '3'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == {'a': '1', 'c': '3'}