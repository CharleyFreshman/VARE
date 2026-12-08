import pytest

from client import FlakyClient


def test_retries_until_success():
    client = FlakyClient(failures=2)
    assert client.fetch("k") == "ok:k"
    assert client.calls == 3


def test_gives_up_after_times():
    client = FlakyClient(failures=99)
    with pytest.raises(ConnectionError):
        client.fetch("k")
    assert client.calls == 3
