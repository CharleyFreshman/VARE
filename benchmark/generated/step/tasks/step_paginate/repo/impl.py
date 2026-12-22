def paginate(total, page, size):
    start = page * size
    return start, start + size
