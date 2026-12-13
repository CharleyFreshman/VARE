import impl

def test_reverse_normal():
    assert impl.reverse_string('hello') == 'olleh'

def test_reverse_empty():
    assert impl.reverse_string('') == ''

def test_reverse_single():
    assert impl.reverse_string('a') == 'a'

def test_process_text():
    assert impl.process_text('abc') == 'CBA'