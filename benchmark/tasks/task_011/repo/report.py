from pager import page_count, page_slice


def page_report(rows, page, size=2):
    return page_slice(rows, page, size)


def page_info(rows, page, size=2):
    return {"page": page, "total_pages": page_count(rows, size)}
