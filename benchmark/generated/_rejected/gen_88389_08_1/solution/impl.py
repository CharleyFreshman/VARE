def normalize_path(path: str) -> str:
    parts = path.replace('\\', '/').split('/')
    result = []
    for part in parts:
        if part == '..':
            if result:
                result.pop()
        elif part and part != '.':
            result.append(part)
    return '/' + '/'.join(result) if path.startswith('/') else '/'.join(result)