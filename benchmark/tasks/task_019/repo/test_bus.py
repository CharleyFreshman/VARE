from bus import EventBus


def test_publish_collects_results():
    bus = EventBus()
    bus.subscribe("t", lambda payload: payload + 1)
    assert bus.publish("t", 1) == [2]


def test_unsubscribe_removes_handler():
    bus = EventBus()
    seen = []
    handler = seen.append
    bus.subscribe("t", handler)
    bus.unsubscribe("t", handler)
    assert bus.publish("t", 1) == []
    assert bus.handlers("t") == 0


def test_exception_isolated():
    bus = EventBus()
    bus.subscribe("t", lambda payload: 1 / 0)
    bus.subscribe("t", lambda payload: "ok")
    assert bus.publish("t", None) == [None, "ok"]
