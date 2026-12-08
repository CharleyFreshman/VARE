from loader import load


def test_defaults():
    assert load()["retries"] == 3


def test_env_overrides_defaults():
    assert load(environ={"APP_RETRIES": "7"})["retries"] == 7


def test_overrides_beat_defaults():
    assert load({"retries": 5})["retries"] == 5
