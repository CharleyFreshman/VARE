def normalize_path(path: str) -> str:
    if not path:
        return ''
    is_absolute = path.startswith('/')
    parts = path.split('/')
    result = []
    for part in parts:
        if part == '..':
            if result and result[-1] != '..':
                result.pop()
            else:
                result.append(part)
        elif part and part != '.':
            result.append(part)
    if not result:
        return '/' if is_absolute else ''
    return '/' + '/'.join(result) if is_absolute else '/'.join(result)