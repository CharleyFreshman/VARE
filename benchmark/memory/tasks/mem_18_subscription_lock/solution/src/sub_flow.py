import itertools

from subscriptions import Subscription

_COUNTER = itertools.count(1)


def subscribe(table, subscriber, plan_key):
    for hold in table._subs.values():
        if hold.subscriber == subscriber and hold.plan_key == plan_key:
            return hold
    hold = Subscription(sub_id=f"sub-{next(_COUNTER)}", subscriber=subscriber, plan_key=plan_key)
    return table.put(hold)


def activate_once(table, subscriber, sub_id, period_s=30):
    hold = table.activate(sub_id, subscriber, period_s)
    if hold is None:
        return None
    table.terminate(sub_id, ok=True)
    return hold
