from impl import snake_case


def test_space():
    assert snake_case('Hello World') == 'hello_world'


def test_dash():
    assert snake_case('a--b  c') == 'a_b_c'


def test_edges():
    assert snake_case(' _x_ ') == 'x'
