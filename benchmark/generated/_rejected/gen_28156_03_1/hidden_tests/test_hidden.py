import impl

def test_empty_csv():
    result = impl.parse_csv('')
    assert result == {'headers': [], 'rows': [], 'types': {}}

def test_single_character():
    result = impl.parse_csv('a')
    assert result == {'headers': ['a'], 'rows': [], 'types': {'a': 'string'}}

def test_whitespace_only():
    result = impl.parse_csv('   ')
    assert result == {'headers': [], 'rows': [], 'types': {}}

def test_single_column_multiple_rows():
    result = impl.parse_csv('col\nval1\nval2')
    assert result['headers'] == ['col']
    assert result['rows'] == [['val1'], ['val2']]
    assert result['types'] == {'col': 'string'}