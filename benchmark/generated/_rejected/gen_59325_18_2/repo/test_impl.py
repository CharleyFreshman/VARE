import impl

def test_csv_type_inference():
    csv_content = '''name,age,score
Alice,25,95.5
Bob,30,87.0
Charlie,35,92.3'''
    result = impl.parse_csv(csv_content)
    
    # 检查类型是否被正确推断
    assert isinstance(result[0]['age'], int), 'age should be int'
    assert isinstance(result[0]['score'], float), 'score should be float'
    assert result[0]['age'] == 25, 'age value incorrect'
    assert result[0]['score'] == 95.5, 'score value incorrect'
    
    # 检查字符串列保持为字符串
    assert isinstance(result[0]['name'], str), 'name should be str'
    assert result[0]['name'] == 'Alice', 'name value incorrect'