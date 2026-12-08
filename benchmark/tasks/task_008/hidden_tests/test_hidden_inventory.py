import pytest

from inventory import Inventory


def test_remove_reduces_total():
    inv = Inventory()
    inv.add("apple", 3)
    inv.remove("apple", 2)
    assert inv.total() == 1


def test_remove_missing_raises_key_error():
    with pytest.raises(KeyError):
        Inventory().remove("ghost", 1)


def test_remove_too_many_raises_value_error():
    inv = Inventory()
    inv.add("apple", 1)
    with pytest.raises(ValueError):
        inv.remove("apple", 2)


def test_negative_qty_raises_value_error():
    with pytest.raises(ValueError):
        Inventory().add("apple", -1)
