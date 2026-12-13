import impl

def test_encode_params_none_value():
    result = impl.encode_params({'key': None})
    assert result == 'key=', f'Expected "key=" but got "{result}"'

def test_encode_params_false_value():
    result = impl.encode_params({'flag': False})
    assert result == 'flag=false', f'Expected "flag=false" but got "{result}"'

def test_decode_params_empty_value():
    result = impl.decode_params('key=')
    assert result == {'key': ''}, f'Expected {{"key": ""}} but got {result}'

def test_decode_params_hex_escape():
    result = impl.decode_params('name=%20')
    assert result == {'name': ' '}, f'Expected {{"name": " "}} but got {result}'