def paginate(total, page, size):
    size = min(max(size, 1), 100)
    page = max(page, 1)
    start = min((page - 1) * size, total)
    return start, min(start + size, total)
