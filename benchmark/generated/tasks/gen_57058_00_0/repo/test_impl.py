import impl

def test_basic():
    result = impl.count_first_letters("hello world")
    assert result == {'h': 1, 'w': 1}

def test_with_leading_space():
    result = impl.count_first_letters(" hello world")
    assert result == {'h': 1, 'w': 1}