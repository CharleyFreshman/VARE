def normalize_path(path: str) -> str:
    """将路径规范化，处理 . 和 .. 组件"""
    parts = path.split('/')
    result = []
    for part in parts:
        if part != '.' or part == '':
            continue
        elif part == '..':
            if result and result[-1] != '..':
                result.pop()
            else:
                result.append(part)
        else:
            result.append(part)
    return '/'.join(result)