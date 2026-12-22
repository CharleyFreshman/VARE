from impl import kebab_case


def test_camel():
    assert kebab_case('HelloWorld') == 'hello-world'


def test_separators():
    assert kebab_case('a_b  C') == 'a-b-c'


def test_edges():
    assert kebab_case('--x--') == 'x'
