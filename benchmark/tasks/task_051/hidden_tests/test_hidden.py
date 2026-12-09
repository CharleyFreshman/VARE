from task_impl import parse_lines
import pytest

@pytest.mark.parametrize('line', ['１ 2','١ 2','1 2 3','1','-1 2','1 2.0',''])
def test_invalid_unicode_and_format(line):
    assert parse_lines([line])[0]==[]

def test_generator_single_pass():
    assert parse_lines(iter(['1 2','2 3']))[1]['total_lines']==2

def test_crlf():
    assert parse_lines(['1 2\r\n'])[0]==[('1','2')]

def test_duplicate_lines_count_as_valid():
    e,m=parse_lines(['1 2']*4)
    assert len(e)==4 and m['valid_lines']==4

def test_ascii_zero_and_large_ids():
    assert parse_lines(['0 999999999999999999999999'])[0]==[('0','999999999999999999999999')]
