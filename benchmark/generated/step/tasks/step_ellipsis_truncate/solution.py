def ellipsis_truncate(s, max_bytes):
    data = s.encode('utf-8')
    if len(data) <= max_bytes:
        return s
    if max_bytes < 3:
        return ''
    cut = data[:max_bytes - 3].decode('utf-8', errors='ignore')
    return cut + '…'
