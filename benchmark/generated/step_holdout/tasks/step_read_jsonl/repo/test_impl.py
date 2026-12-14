from impl import read_jsonl


def test_blank():
    assert read_jsonl('{"a": 1}\n\n{"a": 2}\n') == [{'a': 1}, {'a': 2}]
