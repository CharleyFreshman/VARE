def ellipsis_truncate(s, max_bytes):
    return s.encode('utf-8')[:max_bytes].decode('utf-8') + '…'
