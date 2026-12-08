from loader import load


def test_env_beats_overrides():
    assert load({"retries": 5}, environ={"APP_RETRIES": "9"})["retries"] == 9


def test_bool_and_float_parsed():
    config = load(environ={"APP_DEBUG": "true", "APP_TIMEOUT": "2.5"})
    assert config["debug"] is True
    assert config["timeout"] == 2.5


def test_unknown_env_ignored():
    config = load(environ={"APP_GHOST": "1", "OTHER_X": "1"})
    assert "ghost" not in config


def test_string_kept():
    assert load(environ={"APP_NAME": "prod"})["name"] == "prod"


def test_bool_false_values():
    assert load(environ={"APP_DEBUG": "0"})["debug"] is False


def test_defaults_not_mutated():
    load(environ={"APP_RETRIES": "9"})
    from settings import DEFAULTS

    assert DEFAULTS["retries"] == 3
