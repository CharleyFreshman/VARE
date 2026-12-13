def normalize_path(path):
    parts = path.split('/')
    result = []
    for part in parts:
        if part == '..':
            if result and result[-1] != '..' and result[-1] != '':
                result.pop()
            else:
                result.append(part)
        elif part and part != '.':
            result.append(part)
    return '/' + '/'.join(result)