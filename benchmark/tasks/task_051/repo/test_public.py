from task_impl import parse_lines

def test_basic_valid_and_invalid():
    edges,m=parse_lines(['1 2','1 2','x 3','4',''])
    assert edges==[('1','2'),('1','2')]
    assert m=={'total_lines':5,'valid_lines':2,'invalid_lines':3}

def test_extra_token_rejected():
    edges,m=parse_lines(['1 2 3','7 8'])
    assert edges==[('7','8')] and m['invalid_lines']==1

def test_leading_zeros_preserved():
    assert parse_lines(['001 02'])[0]==[('001','02')]

def test_tabs_and_spaces():
    assert parse_lines(['  1\t2  '])[0]==[('1','2')]

def test_empty():
    assert parse_lines([])==([] ,{'total_lines':0,'valid_lines':0,'invalid_lines':0})
