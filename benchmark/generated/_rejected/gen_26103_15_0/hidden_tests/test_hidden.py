import impl

def test_reverse_two_chars():
    assert impl.reverse_string('ab') == 'ba'

def test_reverse_palindrome():
    assert impl.reverse_string('racecar') == 'racecar'

def test_reverse_unicode():
    assert impl.reverse_string('你好') == '好你'