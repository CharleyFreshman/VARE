import impl

def test_encode_decode_roundtrip():
    """测试编码解码的 round-trip。"""
    original = {'name': '张三', 'city': '北京', 'flag': 'true'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original, f'Expected {original}, got {decoded}'

def test_tilde_not_encoded():
    """测试 ~ 字符不被编码。"""
    params = {'path': '~/documents'}
    encoded = impl.encode_params(params)
    assert '~' in encoded, f'~ 应该保留不编码, 编码结果: {encoded}'

def test_plus_as_space():
    """测试 + 代表空格。"""
    query = 'name=John+Doe&age=25'
    decoded = impl.decode_params(query)
    assert decoded['name'] == 'John Doe', f'+ 应该解码为空格, 得到 {decoded}'