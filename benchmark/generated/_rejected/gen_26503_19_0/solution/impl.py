def paginate(total, page_size, current_page):
    if page_size <= 0 or current_page <= 0:
        return (0, 0), None
    if total <= 0:
        return (0, 0), None
    total_pages = (total + page_size - 1) // page_size
    if current_page > total_pages:
        return (0, 0), None
    start = (current_page - 1) * page_size
    end = min(start + page_size, total)
    next_cursor = current_page + 1 if current_page < total_pages else None
    return (start, end), next_cursor