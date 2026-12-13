def normalize_path(path: str) -> str:
    parts = path.split('/')
    result = []
    for part in parts:
        if part == '' or part == '.':
            continue
        elif part == '..':
            if result and result[-1] != '..':
                result.pop()
            else:
                result.append('..')
        else:
            result.append(part)
    # Remove leading '..' components as they are invalid in absolute paths
    while result and result[0] == '..':
        result.pop(0)
    return '/' + '/'.join(result) if result else '/'