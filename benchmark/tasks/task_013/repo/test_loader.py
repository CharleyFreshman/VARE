from loader import load_order, load_plugins


def test_dependency_before_dependent():
    assert load_order({"a": ["z"], "z": []}) == ["z", "a"]


def test_plugins_are_ready():
    plugins = load_plugins({"api": ["db"], "db": None})
    assert [plugin["name"] for plugin in plugins] == ["db", "api"]
