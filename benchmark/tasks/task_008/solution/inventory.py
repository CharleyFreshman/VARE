class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, name, qty):
        if qty < 0:
            raise ValueError("qty must be non-negative")
        self.items[name] = self.items.get(name, 0) + qty

    def remove(self, name, qty):
        if name not in self.items:
            raise KeyError(name)
        if qty > self.items[name]:
            raise ValueError("insufficient quantity")
        self.items[name] -= qty

    def total(self):
        return sum(self.items.values())
