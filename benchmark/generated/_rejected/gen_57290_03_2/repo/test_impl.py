import impl

def test_csv_parsing():
    csv_content = '''name,age,score
Alice,30,95.5
Bob,25,87.3'''
    result = impl.parse_csv(csv_content)
    assert len(result) == 2
    assert result[0]['name'] == 'Alice'
    assert result[0]['age'] == 30
    assert result[0]['score'] == 95.5
    assert result[1]['name'] == 'Bob'
    assert result[1]['age'] == 25
    assert result[1]['score'] == 87.3