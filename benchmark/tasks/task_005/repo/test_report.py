from report import total_by_category


def test_single_category():
    rows = [{"category": "food", "amount": 10}, {"category": "food", "amount": 5}]
    assert total_by_category(rows) == {"food": 15}
