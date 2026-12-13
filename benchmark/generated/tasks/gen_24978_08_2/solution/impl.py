def normalize_path(path: str) -> str:
    if not path:
        return '/'
    parts = path.split('/')
    result = []
    for part in parts:
        if part == '..':
            if result and result[-1] != '':
                result.pop()
        elif part and part != '.':
            result.append(part)
    return '/' + '/'.join(result) if result else '/'
