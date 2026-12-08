import threading

import pytest

from counter import Counter


def test_commit_rejects_negative():
    counter = Counter()
    with pytest.raises(ValueError):
        counter.commit([1, -1])
    assert counter.value() == 0


def test_add_rejects_non_positive():
    counter = Counter()
    with pytest.raises(ValueError):
        counter.add(0)
    with pytest.raises(ValueError):
        counter.add(-3)
    assert counter.value() == 0


def test_reset():
    counter = Counter()
    counter.commit([5])
    counter.reset()
    assert counter.value() == 0


def test_threads_do_not_lose_updates():
    counter = Counter()
    barrier = threading.Barrier(8)

    def worker():
        barrier.wait()
        for _ in range(500):
            counter.add(1)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert counter.value() == 4000


def test_concurrent_commits():
    counter = Counter()
    barrier = threading.Barrier(4)

    def worker():
        barrier.wait()
        for _ in range(100):
            counter.commit([1, 1])

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert counter.value() == 800
