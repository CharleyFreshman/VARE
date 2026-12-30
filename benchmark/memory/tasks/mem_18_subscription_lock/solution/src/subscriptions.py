from dataclasses import dataclass

DRAFT = "DRAFT"
ACTIVE = "ACTIVE"
CONFIRMED = "CONFIRMED"
LAPSED = "LAPSED"
ENDED_STATES = {CONFIRMED, LAPSED}


@dataclass
class Subscription:
    sub_id: str
    subscriber: str
    plan_key: str = ""
    status: str = DRAFT
    tries: int = 0
    valid_until: float | None = None


class SubscriptionTable:
    def __init__(self, clock=None):
        self._subs: dict[str, Subscription] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, hold):
        self._subs[hold.sub_id] = hold
        return hold

    def get(self, sub_id):
        return self._subs.get(sub_id)

    def activate(self, sub_id, subscriber, period_s):
        if period_s <= 0:
            raise ValueError("period_s 必须大于 0")
        hold = self._subs.get(sub_id)
        if hold is None or hold.subscriber != subscriber or hold.status in ENDED_STATES:
            return None
        now = self._clock()
        if hold.status == ACTIVE and hold.valid_until is not None and hold.valid_until > now:
            return None
        hold.status = ACTIVE
        hold.tries += 1
        hold.valid_until = now + period_s
        return hold

    def terminate(self, sub_id, ok=True):
        hold = self._subs.get(sub_id)
        if hold is None:
            return None
        hold.status = CONFIRMED if ok else LAPSED
        hold.valid_until = None
        return hold
