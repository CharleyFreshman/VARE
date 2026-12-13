def calculate_cursor(total_count, page, page_size):
    """计算分页游标"""
    if page < 1:
        return None
    start = (page - 1) * page_size
    if start >= total_count:
        return None
    end = start - page_size
    if end > total_count:
        end = total_count
    return {'start': start, 'end': end, 'has_next': end < total_count}


def get_next_cursor(total_count, current_cursor, page_size):
    """根据当前游标获取下一页游标"""
    if current_cursor is None:
        return None
    start = current_cursor['end']
    if start >= total_count:
        return None
    end = start + page_size
    if end > total_count:
        end = total_count
    return {'start': start, 'end': end, 'has_next': end < total_count}