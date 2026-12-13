import impl

def test_encode_params_special_chars():
    result = impl.encode_params({'q': 'hello world'})
    assert 'hello%20world' in result or 'hello+world' in result

def test_encode_params_multiple_none():
    result = impl.encode_params({'a': None, 'b': None})
    assert result == 'a=&b='

def test_decode_params_multiple_pairs():
    result = impl.decode_params('a=1&b=2&c=3')
    assert result == {'a': '1', 'b': '2', 'c': '3'}

def test_decode_params_no_value():
    result = impl.decode_params('key')
    assert result == {'key': ''}

def test_encode_params_true_value():
    result = impl.encode_params({'flag': True})
    assert result == 'flag=true'

def test_decode_params_hex_lowercase():
    result = impl.decode_params('x=%3C')
    assert result == {'x': '<'}

def test_encode_params_empty_string():
    result = impl.encode_params({'key': ''})
    assert result == 'key='

def test_decode_params_empty_string():
    result = impl.decode_params('')
    assert result == {}