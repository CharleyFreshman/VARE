import impl

def test_compress_two_pairs():
    assert impl.compress_string('aabb') == 'a2b2'

def test_compress_longer_sequence():
    assert impl.compress_string('aaabbbccc') == 'a3b3c3'

def test_compress_mixed():
    assert impl.compress_string('aabcccccaaa') == 'a2b1c5a3'

def test_compress_single_repeated():
    assert impl.compress_string('aaaaa') == 'a5'

def test_compress_alternating():
    assert impl.compress_string('abab') == 'a1b1a1b1'