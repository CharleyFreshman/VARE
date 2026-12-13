import impl

def test_paginate_empty_items():
    result, cursor = impl.paginate([], 1, 10)
    assert result == []
    assert cursor is None

def test_paginate_page_beyond_total():
    items = [1, 2, 3]
    result, cursor = impl.paginate(items, 10, 2)
    assert result == []
    assert cursor is None

def test_paginate_exact_last_page():
    items = [1, 2, 3, 4, 5]
    result, cursor = impl.paginate(items, 3, 2)
    assert result == [5]
    assert cursor is None

def test_paginate_single_item():
    result, cursor = impl.paginate([1], 1, 1)
    assert result == [1]
    assert cursor is None

def test_paginate_page_size_one():
    items = [1, 2, 3]
    result, cursor = impl.paginate(items, 2, 1)
    assert result == [2]
    assert cursor == 'page:3'