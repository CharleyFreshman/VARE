import impl

def test_parse_csv_empty_content():
    result = impl.parse_csv('')
    assert result == {'headers': [], 'rows': [], 'types': {}}

def test_parse_csv_only_headers():
    result = impl.parse_csv('a,b,c')
    assert result['headers'] == ['a', 'b', 'c']
    assert result['rows'] == []
    assert result['types'] == {'a': 'str', 'b': 'str', 'c': 'str'}

def test_parse_csv_with_data():
    result = impl.parse_csv('name,age,score\nAlice,30,95.5\nBob,25,87.0')
    assert result['headers'] == ['name', 'age', 'score']
    assert result['rows'] == [['Alice', '30', '95.5'], ['Bob', '25', '87.0']]
    assert result['types']['name'] == 'str'
    assert result['types']['age'] == 'int'
    assert result['types']['score'] == 'float'