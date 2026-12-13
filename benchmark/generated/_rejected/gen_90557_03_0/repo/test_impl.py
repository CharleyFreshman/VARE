import pandas as pd
import tempfile
import os
from impl import parse_csv

def test_csv_type_inference():
    """测试 CSV 解析器的类型推断"""
    csv_content = """name,age,height,score
Alice,30,5.5,85.5
Bob,25,6.0,90.0
Charlie,35,5.8,88.0
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        temp_path = f.name
    
    try:
        result = parse_csv(temp_path)
        
        # 检查 age 列是否被推断为 int 类型
        assert result['age'].dtype == 'int64', f"age 列应为 int64 类型，但得到 {result['age'].dtype}"
        
        # 检查 height 列是否被推断为 float 类型
        assert result['height'].dtype == 'float64', f"height 列应为 float64 类型，但得到 {result['height'].dtype}"
        
        # 检查 score 列是否被推断为 float 类型
        assert result['score'].dtype == 'float64', f"score 列应为 float64 类型，但得到 {result['score'].dtype}"
    finally:
        os.unlink(temp_path)