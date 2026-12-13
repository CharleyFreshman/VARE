import impl

def test_parse_csv_whitespace_only():
    result = impl.parse_csv('   \n\n  ')
    assert result == {'headers': [], 'rows': [], 'types': {}}

def test_parse_csv_single_column():
    result = impl.parse_csv('x\n1\n2\n3')
    assert result['headers'] == ['x']
    assert result['rows'] == [['1'], ['2'], ['3']]
    assert result['types']['x'] == 'int'

def test_parse_csv_mixed_types():
    result = impl.parse_csv('a,b\n1,hello\n2.5,world\n3,test')
    assert result['types']['a'] == 'int'
    assert result['types']['b'] == 'str'

def test_parse_csv_trailing_newline():
    result = impl.parse_csv('x,y\n1,2\n')
    assert result['rows'] == [['1', '2']]

def test_parse_csv_empty_rows():
    result = impl.parse_csv('a,b\n\n1,2\n')
    assert result['rows'] == [['1', '2']]

def test_parse_csv_all_empty_cells():
    result = impl.parse_csv('a,b\n,')
    assert result['rows'] == [['', '']]
    assert result['types']['a'] == 'str'
    assert result['types']['b'] == 'str'