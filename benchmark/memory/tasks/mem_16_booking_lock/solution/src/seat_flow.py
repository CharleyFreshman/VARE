import itertools

from seat_locks import SeatHold

_COUNTER = itertools.count(1)


def claim_seat(table, agent, request_key):
    for hold in table._seats.values():
        if hold.agent == agent and hold.request_key == request_key:
            return hold
    hold = SeatHold(seat_id=f"seat-{next(_COUNTER)}", agent=agent, request_key=request_key)
    return table.put(hold)


def run_claim(table, agent, seat_id, ttl_s=30):
    hold = table.book(seat_id, agent, ttl_s)
    if hold is None:
        return None
    table.finalize(seat_id, ok=True)
    return hold
