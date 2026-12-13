def paginate(items, page, page_size):
    """分页函数，返回当前页项目和游标。
    
    Args:
        items: 所有项目的列表
        page: 请求的页码（1-indexed）
        page_size: 每页项目数
    
    Returns:
        tuple: (当前页项目列表, 下一页游标或None)
    """
    if page <= 0:
        page = 1
    
    start = (page - 1) * page_size
    end = start + page_size
    
    if start >= len(items):
        return [], None
    
    current_items = items[start:end]
    
    next_page = page + 1
    next_start = (next_page - 1) * page_size
    if next_start >= len(items):
        return current_items, None
    
    cursor = f"page:{next_page}"
    return current_items, cursor
