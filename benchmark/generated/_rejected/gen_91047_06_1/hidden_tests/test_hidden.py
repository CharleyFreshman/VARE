import impl

def test_encode_unicode_comprehensive():
    original = {'emoji': '😀', 'chinese': '中文测试', 'japanese': '日本語', 'arabic': 'مرحبا'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original

def test_decode_plus_as_space():
    encoded = {'key': 'hello+world'}
    decoded = impl.decode_params(encoded)
    assert decoded['key'] == 'hello world'

def test_encode_preserves_non_string():
    original = {'num': 42, 'flag': True, 'items': [1, 2, 3]}
    encoded = impl.encode_params(original)
    assert encoded == original

def test_decode_preserves_non_string():
    encoded = {'num': 42, 'flag': True}
    decoded = impl.decode_params(encoded)
    assert decoded == encoded

def test_empty_string():
    original = {'empty': ''}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original

def test_multiple_special_chars():
    original = {'url': 'https://example.com?a=1&b=2', 'path': '/usr/local/bin'}
    encoded = impl.encode_params(original)
    decoded = impl.decode_params(encoded)
    assert decoded == original