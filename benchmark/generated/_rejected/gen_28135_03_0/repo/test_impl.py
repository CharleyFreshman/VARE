import impl

def test_csv_type_inference():
    csv_content = '''name,age,score
Alice,25,95.5
Bob,,80.0
,,70.0'''
    result = impl.parse_csv(csv_content)
    
    assert result['headers'] == ['name', 'age', 'score']
    assert result['types']['name'] == 'string'
    assert result['types']['age'] == 'numeric'
    assert result['types']['score'] == 'numeric'
    
    assert result['rows'][0]['name'] == 'Alice'
    assert result['rows'][0]['age'] == '25'
    assert result['rows'][1]['age'] == ''
    assert result['rows'][2]['name'] == ''