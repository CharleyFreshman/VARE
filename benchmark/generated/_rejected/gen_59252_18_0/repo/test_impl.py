import impl

def test_integer_parsing():
    result = impl.parse_csv('1,2,3')
    assert result == [[1, 2, 3]], f'Expected [[1, 2, 3]], got {result}'

def test_mixed_types():
    result = impl.parse_csv('1,2.5,hello')
    assert result == [[1, 2.5, 'hello']], f'Expected [[1, 2.5, "hello"]], got {result}'

def test_float_parsing():
    result = impl.parse_csv('1.5,2.0,3.14')
    assert result == [[1.5, 2.0, 3.14]], f'Expected [[1.5, 2.0, 3.14]], got {result}'