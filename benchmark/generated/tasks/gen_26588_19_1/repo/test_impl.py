import impl

def test_paginate_normal():
    items = ['a', 'b', 'c', 'd', 'e', 'f']
    result, cursor = impl.paginate(items, 1, 3)
    assert result == ['a', 'b', 'c']
    assert cursor == 'page:2'
    
    result, cursor = impl.paginate(items, 2, 3)
    assert result == ['d', 'e', 'f']
    assert cursor is None
    
    result, cursor = impl.paginate(items, 3, 3)
    assert result == []
    assert cursor is None

def test_paginate_zero_page():
    items = ['a', 'b', 'c']
    result, cursor = impl.paginate(items, 0, 2)
    assert result == ['a', 'b']
    assert cursor == 'page:2'

def test_paginate_negative_page():
    items = ['x', 'y', 'z']
    result, cursor = impl.paginate(items, -1, 2)
    assert result == ['x', 'y']
    assert cursor == 'page:2'