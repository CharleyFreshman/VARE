import impl

def test_empty_string_column():
    """测试空字符串列被正确识别为字符串类型"""
    content = "name,value\nAlice,\nBob,100\n"  # value 列有空字符串
    result = impl.parse_csv(content)
    assert result[0]['value'] == ''  # 空字符串不应变为 None 或 0
    assert result[1]['value'] == 100  # 非空值应推断为 int
    assert isinstance(result[0]['value'], str)
    assert isinstance(result[1]['value'], int)

def test_all_empty_column():
    """测试全空列返回字符串类型"""
    content = "name,note\nAlice,\nBob,\n"  # note 列全是空
    result = impl.parse_csv(content)
    assert result[0]['note'] == ''
    assert result[1]['note'] == ''
    assert isinstance(result[0]['note'], str)