from config import DEFAULTS, load_config


def test_override_debug():
    assert load_config({"debug": True}) == {"debug": True, "retries": 3}


def test_empty_user_returns_copy():
    cfg = load_config({})
    cfg["debug"] = True
    assert DEFAULTS["debug"] is False


def test_unknown_key_kept():
    assert load_config({"timeout": 5})["timeout"] == 5
