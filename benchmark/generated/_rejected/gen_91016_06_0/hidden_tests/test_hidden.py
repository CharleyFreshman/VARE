import impl

def test_special_chars_preserved():
    """测试特殊字符的正确编码。"""
    params = {'key': 'value with spaces & ampersand'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params

def test_empty_string():
    """测试空字符串处理。"""
    assert impl.decode_params('') == {}
    assert impl.decode_params(None) == {}

def test_multiple_values_same_key():
    """测试同一 key 多值的处理。"""
    query = 'tag=python&tag=web'
    decoded = impl.decode_params(query)
    assert 'tag' in decoded

def test_unicode_keys():
    """测试 Unicode key。"""
    params = {'用户': '值'}
    encoded = impl.encode_params(params)
    decoded = impl.decode_params(encoded)
    assert decoded == params

def test_rfc3986_safe_chars():
    """测试 RFC3986 允许的安全字符。"""
    params = {'path': '/api/v1/users', 'filter': 'name=test'}
    encoded = impl.encode_params(params)
    assert '/' in encoded or '%2F' in encoded