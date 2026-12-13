import pytest
import pandas as pd
from impl import parse_csv

def test_mixed_string_column():
    """测试混合字符串和缺失值的列应该推断为字符串类型"""
    csv_content = """name,value
    ABC,1
    DEF,
    GHI,3
    """
    df = parse_csv(csv_content)
    # name 列包含字符串，应该是字符串类型
    assert df['name'].dtype == 'object' or str(df['name'].dtype).startswith('str')

def test_integer_column_with_missing():
    """测试全为整数的列（含缺失值）应该推断为整数类型"""
    csv_content = """id,value
    1,100
    ,200
    3,300
    """
    df = parse_csv(csv_content)
    # id 列是整数，应该是整数类型
    assert df['id'].dtype == 'int64'