from stats import sum_upto


def test_sum_upto_one():
    assert sum_upto(1) == 1


def test_sum_upto_zero():
    assert sum_upto(0) == 0


def test_sum_upto_ten():
    assert sum_upto(10) == 55
