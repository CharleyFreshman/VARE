from inventory import Inventory


def test_add_and_total():
    inv = Inventory()
    inv.add("apple", 3)
    assert inv.total() == 3
