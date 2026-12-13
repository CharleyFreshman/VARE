import impl

def test_parse_csv_basic():
    result = impl.parse_csv('a,b,c\n1,2,3\n4,5,6')
    assert result['headers'] == ['a', 'b', 'c']
    assert result['rows'] == [['1', '2', '3'], ['4', '5', '6']]
    assert result['types'] == {'a': 'string', 'b': 'string', 'c': 'string'}

def test_parse_csv_empty_content():
    result = impl.parse_csv('')
    assert result == []

def test_parse_csv_single_char():
    result = impl.parse_csv('x')
    assert result['headers'] == ['x']
    assert result['rows'] == []
    assert result['types'] == {'x': 'string'}