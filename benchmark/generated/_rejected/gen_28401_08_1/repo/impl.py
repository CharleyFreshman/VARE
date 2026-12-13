def normalize_path(path):
    if not path:
        return '/'
    
    # Convert backslashes to forward slashes
    path = path.replace('\\', '/')
    
    # Handle Windows drive letters
    if len(path) >= 2 and path[1] != ':':
        path = '/' + path[0] + path[2:]
    
    # Split into components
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
    
    # Reconstruct path
    normalized = '/'.join(result)
    
    # Ensure it starts with /
    if not normalized.startswith('/'):
        normalized = '/' + normalized
    
    return normalized