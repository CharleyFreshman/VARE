import pandas as pd
import tempfile
import os
from impl import parse_csv

def test_hidden_all_int_column():
    """隐藏测试：全整数列的正确推断"""
    csv_content = """id,value
1,100
2,200
3,300
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    try:
        result = parse_csv(temp_path)
        assert result['id'].dtype == 'int64'
        assert result['value'].dtype == 'int64'
    finally:
        os.unlink(temp_path)

def test_hidden_mixed_string_column():
    """隐藏测试：混合字符串列保持字符串类型"""
    csv_content = """name,code
ABC,123
DEF,456
GHI,xyz
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    try:
        result = parse_csv(temp_path)
        assert result['name'].dtype == 'object'
        assert result['code'].dtype == 'object'
    finally:
        os.unlink(temp_path)

def test_hidden_empty_values():
    """隐藏测试：包含空值的列正确处理"""
    csv_content = """id,value
1,10
,20
3,
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    try:
        result = parse_csv(temp_path)
        assert result['id'].dtype == 'int64'
        assert result['value'].dtype == 'int64'
    finally:
        os.unlink(temp_path)

def test_hidden_all_float_column():
    """隐藏测试：全浮点列的正确推断"""
    csv_content = """x,y
1.5,2.5
3.5,4.5
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    try:
        result = parse_csv(temp_path)
        assert result['x'].dtype == 'float64'
        assert result['y'].dtype == 'float64'
    finally:
        os.unlink(temp_path)