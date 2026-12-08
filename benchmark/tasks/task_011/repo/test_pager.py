from report import page_info, page_report


def test_first_page_is_one_based():
    assert page_report(["a", "b", "c", "d"], 1, 2) == ["a", "b"]


def test_out_of_range_is_empty():
    assert page_report(["a", "b"], 9, 2) == []


def test_page_info_total():
    assert page_info(["a", "b", "c"], 1, 2)["total_pages"] == 2
