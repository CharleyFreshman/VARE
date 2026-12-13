import impl

def test_csv_parsing_and_type_inference():
    csv_content = '''name,age,height
Alice,30,5.5
Bob,25,6.0
Charlie,35,5.8'''
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    
    assert isinstance(data[0]['age'], int), 'age should be int'
    assert isinstance(data[0]['height'], float), 'height should be float'
    assert data[0]['age'] == 30, 'age value incorrect'
    assert data[0]['height'] == 5.5, 'height value incorrect'