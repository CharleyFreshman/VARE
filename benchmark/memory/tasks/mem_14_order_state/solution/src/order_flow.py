import itertools

from order_locks import OrderHold

_COUNTER = itertools.count(1)


def place_order(table, buyer, idem_key):
    for hold in table._orders.values():
        if hold.buyer == buyer and hold.idem_key == idem_key:
            return hold
    hold = OrderHold(order_id=f"order-{next(_COUNTER)}", buyer=buyer, idem_key=idem_key)
    return table.put(hold)


def process_once(table, buyer, order_id, hold_s=30):
    hold = table.take_lock(order_id, buyer, hold_s)
    if hold is None:
        return None
    table.complete(order_id, ok=True)
    return hold
