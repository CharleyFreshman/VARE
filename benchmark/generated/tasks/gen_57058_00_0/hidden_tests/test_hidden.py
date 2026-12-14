import impl

def test_trailing_space():
    result = impl.count_first_letters("hello world ")
    assert result == {'h': 1, 'w': 1}

def test_multiple_spaces():
    result = impl.count_first_letters("hello  world")
    assert result == {'h': 1, 'w': 1}

def test_tabs_and_newlines():
    result = impl.count_first_letters("hello\tworld\nagain")
    assert result == {'h': 1, 'w': 1, 'a': 1}

def test_empty_string():
    result = impl.count_first_letters("")
    assert result == {}

def test_only_spaces():
    result = impl.count_first_letters("   ")
    assert result == {}