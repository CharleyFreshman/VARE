def truncate_bytes(s, n):
    return s.encode('utf-8')[:n].decode('utf-8', errors='ignore')
