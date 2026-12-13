import impl

def test_compress_basic():
    assert impl.compress_string('aaabbc') == 'a3b2c1'

def test_compress_single_char():
    assert impl.compress_string('a') == 'a1'

def test_compress_no_repeats():
    assert impl.compress_string('abc') == 'a1b1c1'

def test_compress_all_same():
    assert impl.compress_string('aaaa') == 'a4'

def test_compress_empty():
    assert impl.compress_string('') == ''