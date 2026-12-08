class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, name, qty):
        raise NotImplementedError

    def remove(self, name, qty):
        raise NotImplementedError

    def total(self):
        raise NotImplementedError
