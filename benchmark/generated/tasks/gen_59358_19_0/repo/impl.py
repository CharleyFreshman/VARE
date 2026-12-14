def calculate_cursor(page: int, page_size: int) -> int:
    """计算分页游标"""
    if page <= 0 or page_size <= 0:
        return 0
    return page * page_size

def get_page_items(items: list, page: int, page_size: int) -> list:
    """获取指定页的数据"""
    cursor = calculate_cursor(page, page_size)
    if cursor >= len(items):
        return []
    return items[cursor:cursor - page_size]