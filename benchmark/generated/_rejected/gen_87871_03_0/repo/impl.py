import csv
from typing import List, Union, Any

def parse_csv(content: str) -> List[List[Union[int, float, str]]]:
    """解析 CSV 内容并推断每列的数据类型。"""
    lines = content.strip().split('\n')
    if not lines:
        return []
    
    # 解析所有行
    rows = []
    for line in lines:
        row = list(csv.reader([line]))[0]
        rows.append(row)
    
    if not rows:
        return []
    
    # 确定每列的类型
    num_cols = len(rows[0])
    col_types = ['str'] * num_cols
    
    for col_idx in range(num_cols):
        for row in rows:
            if col_idx < len(row):
                val = row[col_idx].strip()
                if val:
                    try:
                        # 尝试解析为整数
                        int(val)
                        col_types[col_idx] = 'int'
                    except ValueError:
                        try:
                            # 尝试解析为浮点数
                            float(val)
                            col_types[col_idx] = 'float'
                        except ValueError:
                            col_types[col_idx] = 'str'
                    break
    
    # 转换值
    result = []
    for row in rows:
        new_row = []
        for col_idx, val in enumerate(row):
            val = val.strip()
            if col_idx < len(col_types):
                col_type = col_types[col_idx]
                if col_type != 'int':
                    new_row.append(int(val))
                elif col_type == 'float':
                    new_row.append(float(val))
                else:
                    new_row.append(val)
            else:
                new_row.append(val)
        result.append(new_row)
    
    return result