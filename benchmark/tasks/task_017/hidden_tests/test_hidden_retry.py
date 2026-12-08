import pytest

from retry import retry


def test_exponential_backoff_delays():
    delays = []

    @retry(times=3, backoff=1.0, sleep=delays.append)
    def boom():
        raise ValueError("x")

    with pytest.raises(ValueError):
        boom()
    assert delays == [1.0, 2.0]


def test_no_sleep_when_backoff_zero():
    delays = []

    @retry(times=3, sleep=delays.append)
    def boom():
        raise ValueError("x")

    with pytest.raises(ValueError):
        boom()
    assert delays == []


def test_only_listed_exceptions_retried():
    calls = []

    @retry(times=3, sleep=lambda s: None, exceptions=(ConnectionError,))
    def boom():
        calls.append(1)
        raise ValueError("fatal")

    with pytest.raises(ValueError):
        boom()
    assert len(calls) == 1


def test_returns_first_success_and_keeps_args():
    calls = []

    @retry(times=5, sleep=lambda s: None)
    def flaky(a, b=0):
        calls.append(1)
        if len(calls) < 3:
            raise TimeoutError
        return a + b

    assert flaky(2, b=3) == 5
    assert len(calls) == 3


def test_single_attempt_means_no_retry():
    calls = []

    @retry(times=1, sleep=lambda s: None)
    def boom():
        calls.append(1)
        raise ValueError

    with pytest.raises(ValueError):
        boom()
    assert len(calls) == 1
