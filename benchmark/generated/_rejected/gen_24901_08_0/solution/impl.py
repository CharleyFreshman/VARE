def normalize_path(path: str) -> str:
    """将路径规范化为标准形式"""
    if not path:
        return '.'
    # 统一分隔符
    normalized = path.replace('\\', '/')
    parts = normalized.split('/')
    result = []
    for part in parts:
        if part == '..':
            if result and result[-1] != '..':
                result.pop()
            else:
                result.append('..')
        elif part and part != '.':
            result.append(part)
    # 处理根目录情况
    if normalized.startswith('/') and result and not result[0].startswith('..'):
        result[0] = '/' + result[0]
    return '/'.join(result) if result else '.'
