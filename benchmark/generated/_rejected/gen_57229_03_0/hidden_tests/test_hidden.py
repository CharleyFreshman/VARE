import impl

def test_hidden_integer_detection():
    csv_content = '''id,value
1,100
2,200''' 
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert isinstance(data[0]['id'], int)
    assert isinstance(data[0]['value'], int)

def test_hidden_float_detection():
    csv_content = '''x,y
1.5,2.5''' 
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert isinstance(data[0]['x'], float)
    assert isinstance(data[0]['y'], float)

def test_hidden_string_preserved():
    csv_content = '''name,city
Alice,NYC''' 
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert isinstance(data[0]['name'], str)
    assert isinstance(data[0]['city'], str)

def test_hidden_mixed_numbers():
    csv_content = '''a,b
1,2.5
3.0,4''' 
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert isinstance(data[0]['a'], int)
    assert isinstance(data[0]['b'], float)
    assert isinstance(data[1]['a'], float)
    assert isinstance(data[1]['b'], int)