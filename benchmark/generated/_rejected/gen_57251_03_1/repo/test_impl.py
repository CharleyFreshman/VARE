import impl

def test_csv_type_inference():
    csv_content = '''name,age,score,active
Alice,25,95.5,true
Bob,30,87.0,false'''
    result = impl.parse_csv(csv_content)
    assert result[0]['age'] == 25
    assert result[0]['score'] == 95.5
    assert result[0]['active'] == True
    assert result[1]['age'] == 30
    assert result[1]['active'] == False