STATES = ["pending", "paid", "shipped", "cancelled"]


def apply_event(state, event):
    return {"pay": "paid", "ship": "shipped", "cancel": "cancelled"}.get(event, state)
