from dataclasses import dataclass

NEW = "NEW"
LOCKED = "LOCKED"
FILLED = "FILLED"
VOID = "VOID"
CLOSED_STATES = {FILLED, VOID}


@dataclass
class OrderHold:
    order_id: str
    buyer: str
    idem_key: str = ""
    status: str = NEW
    tries: int = 0
    deadline: float | None = None


class OrderTable:
    def __init__(self, clock=None):
        self._orders: dict[str, OrderHold] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, hold):
        self._orders[hold.order_id] = hold
        return hold

    def get(self, order_id):
        return self._orders.get(order_id)

    def take_lock(self, order_id, buyer, hold_s):
        if hold_s <= 0:
            raise ValueError("hold_s 必须大于 0")
        hold = self._orders.get(order_id)
        if hold is None or hold.buyer != buyer or hold.status in CLOSED_STATES:
            return None
        now = self._clock()
        if hold.status == LOCKED and hold.deadline is not None and hold.deadline > now:
            return None
        hold.status = LOCKED
        hold.tries += 1
        hold.deadline = now + hold_s
        return hold

    def complete(self, order_id, ok=True):
        hold = self._orders.get(order_id)
        if hold is None:
            return None
        hold.status = FILLED if ok else VOID
        hold.deadline = None
        return hold
