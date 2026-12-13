def calculate_cursor(page, page_size, total):
    """计算分页游标位置"""
    if page < 1 or page_size < 1:
        return 0
    cursor = (page - 1) * page_size
    if cursor >= total:
        return total
    if cursor + page_size > total:
        return total
    return cursor

def get_page_range(cursor, page_size, total):
    """获取分页范围"""
    start = cursor
    end = min(cursor + page_size, total)
    return (start, end)