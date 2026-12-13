def calculate_cursor(page: int, page_size: int, total_items: int) -> int:
    """计算分页游标值"""
    if total_items == 0:
        return 0
    total_pages = (total_items + page_size - 1) // page_size
    if page > total_pages:
        page = total_pages
    if page < 1:
        page = 1
    return (page - 1) * page_size

def get_pagination_info(page: int, page_size: int, total_items: int) -> dict:
    """获取分页信息"""
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 1
    if total_items == 0:
        return {
            'page': page,
            'page_size': page_size,
            'total_items': 0,
            'total_pages': 0,
            'cursor': 0,
            'has_next': False,
            'has_prev': False
        }
    total_pages = (total_items + page_size - 1) // page_size
    cursor = calculate_cursor(page, page_size, total_items)
    return {
        'page': page,
        'page_size': page_size,
        'total_items': total_items,
        'total_pages': total_pages,
        'cursor': cursor,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }