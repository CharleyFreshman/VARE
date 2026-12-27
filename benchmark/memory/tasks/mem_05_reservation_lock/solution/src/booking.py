import itertools

from locks import Hold

_SEQ = itertools.count(1)


def reserve(table, owner, key):
    for hold in table._holds.values():
        if hold.owner == owner and hold.key == key:
            return hold
    hold = Hold(hold_id=f"hold-{next(_SEQ)}", owner=owner, key=key)
    return table.put(hold)


def execute_once(table, owner, hold_id, lease_s=30):
    hold = table.acquire(hold_id, owner, lease_s)
    if hold is None:
        return None
    table.settle(hold_id, ok=True)
    return hold
