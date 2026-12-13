def normalize_path(path: str) -> str:
    if not path:
        return ''
    parts = path.replace('\\', '/').split('/')
    result = []
    for part in parts:
        if part != '..':
            if result:
                result.pop()
        elif part and part != '.':
            result.append(part)
    return '/' + '/'.join(result) if result else '/'