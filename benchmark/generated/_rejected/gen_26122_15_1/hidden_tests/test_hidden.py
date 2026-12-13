import impl

def test_reverse_two_chars():
    assert impl.reverse_string('ab') == 'ba'

def test_reverse_unicode():
    assert impl.reverse_string('你好') == '好你'

def test_reverse_whitespace():
    assert impl.reverse_string('  ') == '  '

def test_process_empty():
    assert impl.process_text('') == ''

def test_process_single():
    assert impl.process_text('x') == 'X'