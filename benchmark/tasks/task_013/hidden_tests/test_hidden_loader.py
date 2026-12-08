import pytest

from loader import load_order
from registry import normalize


def test_respects_declared_dependencies():
    deps = {"db": ["config"], "config": [], "web": ["db", "config"]}
    order = load_order(deps)
    assert order.index("config") < order.index("db") < order.index("web")


def test_stable_tie_break():
    assert load_order({"b": [], "a": []}) == ["a", "b"]


def test_cycle_detected():
    with pytest.raises(ValueError):
        load_order({"a": ["b"], "b": ["a"]})


def test_missing_dependency_raises():
    with pytest.raises(KeyError):
        load_order({"a": ["ghost"]})


def test_normalize_none():
    assert normalize(None) == []


def test_self_cycle_detected():
    with pytest.raises(ValueError):
        load_order({"a": ["a"]})
