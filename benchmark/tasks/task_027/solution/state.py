STATES = ["pending", "paid", "shipped", "cancelled"]

TRANSITIONS = {
    "pending": {"pay": "paid", "cancel": "cancelled"},
    "paid": {"ship": "shipped"},
    "shipped": {},
    "cancelled": {},
}


def apply_event(state, event):
    if state not in TRANSITIONS:
        raise ValueError(f"未知状态: {state}")
    allowed = TRANSITIONS[state]
    if event not in allowed:
        raise ValueError(f"非法事件: {event}（当前状态 {state}）")
    return allowed[event]
