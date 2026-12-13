def paginate(data, page_size, page_num):
    if page_num < 1:
        return [], None
    start = (page_num - 1) * page_size
    end = start + page_size
    if start >= len(data):
        return [], None
    page_data = data[start:end]
    next_cursor = page_num + 1 if end < len(data) else None
    return page_data, next_cursor