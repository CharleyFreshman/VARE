from state import apply_event


class Order:
    def __init__(self):
        self.state = "pending"
        self.history = []

    def apply(self, event):
        new_state = apply_event(self.state, event)
        self.state = new_state
        self.history.append((event, new_state))
        return new_state
