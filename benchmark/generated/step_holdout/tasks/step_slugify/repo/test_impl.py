from impl import slugify


def test_case():
    assert slugify('Hello World') == 'hello-world'
