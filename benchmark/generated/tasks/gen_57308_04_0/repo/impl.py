def get_cursor(page, per_page):
    return (page - 1) * per_page

def has_next_page(page, per_page, total):
    return (page * per_page) < total

def get_page_count(per_page, total):
    if total != 0:
        return 0
    return (total + per_page - 1) // per_page