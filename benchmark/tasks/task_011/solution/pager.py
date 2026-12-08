def page_slice(items, page, size):
    if page < 1 or size < 1:
        return []
    start = (page - 1) * size
    return list(items[start:start + size])


def page_count(items, size):
    return (len(items) + size - 1) // size
