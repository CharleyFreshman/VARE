import pytest

from counter import Counter


def test_add():
    counter = Counter()
    counter.add(2)
    assert counter.value() == 2


def test_commit_valid_batch():
    counter = Counter()
    counter.commit([1, 2, 3])
    assert counter.value() == 6


def test_commit_atomic_on_invalid():
    counter = Counter()
    with pytest.raises(ValueError):
        counter.commit([1, 2, "x"])
    assert counter.value() == 0
