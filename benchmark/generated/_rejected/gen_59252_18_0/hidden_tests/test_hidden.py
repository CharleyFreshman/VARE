import impl

def test_negative_integers():
    result = impl.parse_csv('-1,-2,-3')
    assert result == [[-1, -2, -3]], f'Expected [[-1, -2, -3]], got {result}'

def test_negative_floats():
    result = impl.parse_csv('-1.5,-2.0,-3.14')
    assert result == [[-1.5, -2.0, -3.14]], f'Expected [[-1.5, -2.0, -3.14]], got {result}'

def test_scientific_notation():
    result = impl.parse_csv('1e2,2.5e-1,3.14e0')
    assert result == [[100.0, 0.25, 3.14]], f'Expected [[100.0, 0.25, 3.14]], got {result}'

def test_empty_string():
    result = impl.parse_csv(',,')
    assert result == [['', '', '']], f'Expected [["", "", ""]], got {result}'

def test_whitespace_handling():
    result = impl.parse_csv(' 1 , 2.5 , hello ')
    assert result == [[1, 2.5, 'hello']], f'Expected [[1, 2.5, "hello"]], got {result}'

def test_file_parsing():
    content = 'a,b,c\n1,2,3\n4.5,5.5,6.5'
    result = impl.parse_csv_file(content)
    assert result == [['a', 'b', 'c'], [1, 2, 3], [4.5, 5.5, 6.5]], f'Got {result}'