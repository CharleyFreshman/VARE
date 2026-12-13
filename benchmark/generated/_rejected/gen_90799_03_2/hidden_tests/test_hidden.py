import pytest
import pandas as pd
from impl import parse_csv_with_inference


def test_all_missing_column():
    csv_data = "a,b,c\n1,,3\n4,5,\n7,8,9"  # b 列全是缺失值
    df = parse_csv_with_inference(csv_data)
    assert df['a'].dtype == 'int64'
    assert df['c'].dtype == 'int64'


def test_float_column_with_missing():
    csv_data = "x,y,z\n1.5,2.5,\n3.5,4.5,5.5"  # y 列有缺失值
    df = parse_csv_with_inference(csv_data)
    assert df['x'].dtype == 'float64'
    assert df['z'].dtype == 'float64'


def test_mixed_type_column():
    csv_data = "col\n1\n2.5\n3"  # 混合整数和浮点数
    df = parse_csv_with_inference(csv_data)
    assert df['col'].dtype == 'float64'


def test_string_column_unchanged():
    csv_data = "name,age\nAlice,25\nBob,\nCharlie,30"  # age 列有缺失值但是字符串
    df = parse_csv_with_inference(csv_data)
    assert df['name'].dtype == 'object'
    assert df['age'].dtype == 'object'