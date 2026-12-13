import pytest
import pandas as pd
from impl import parse_csv

def test_hidden_mixed_string_column():
    """隐藏测试：混合字符串和缺失值的列必须是字符串类型"""
    csv_content = """name,value
    ABC,1
    DEF,
    GHI,3
    """
    df = parse_csv(csv_content)
    assert df['name'].dtype == 'object'

def test_hidden_empty_values():
    """隐藏测试：全为整数的列（含缺失值）必须是整数类型"""
    csv_content = """id,value
    1,100
    ,200
    3,300
    """
    df = parse_csv(csv_content)
    assert df['id'].dtype == 'int64'

def test_hidden_pure_integer():
    """隐藏测试：纯整数列应该保持整数类型"""
    csv_content = """id,value
    1,100
    2,200
    3,300
    """
    df = parse_csv(csv_content)
    assert df['id'].dtype == 'int64'

def test_hidden_pure_float():
    """隐藏测试：纯浮点列应该保持浮点类型"""
    csv_content = """id,value
    1.5,100
    2.5,200
    3.5,300
    """
    df = parse_csv(csv_content)
    assert df['id'].dtype == 'float64'