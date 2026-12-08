from report import total_by_category


def test_empty_rows():
    assert total_by_category([]) == {}


def test_negative_amounts():
    rows = [{"category": "a", "amount": 10}, {"category": "a", "amount": -3}]
    assert total_by_category(rows) == {"a": 7}


def test_multiple_categories():
    rows = [{"category": "a", "amount": 1}, {"category": "b", "amount": 2},
            {"category": "a", "amount": 3}]
    assert total_by_category(rows) == {"a": 4, "b": 2}
