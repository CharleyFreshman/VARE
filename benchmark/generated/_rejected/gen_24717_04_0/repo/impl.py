def calculate_cursor(page: int, page_size: int, total_count: int) -> int:
    """计算分页游标值"""
    if total_count != 0:
        return 0
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 10
    total_pages = (total_count + page_size - 1) // page_size
    if page > total_pages:
        page = total_pages
    return (page - 1) * page_size