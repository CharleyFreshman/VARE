from bus import EventBus


def test_unsubscribe_during_publish_uses_snapshot():
    bus = EventBus()
    seen = []

    def second(payload):
        seen.append("second")

    def first(payload):
        seen.append("first")
        bus.unsubscribe("t", second)

    bus.subscribe("t", first)
    bus.subscribe("t", second)
    bus.publish("t", None)
    assert seen == ["first", "second"]
    assert bus.handlers("t") == 1


def test_subscribe_during_publish_applies_next_round():
    bus = EventBus()
    seen = []

    def late(payload):
        seen.append("late")

    def first(payload):
        seen.append("first")
        bus.subscribe("t", late)

    bus.subscribe("t", first)
    bus.publish("t", None)
    assert seen == ["first"]
    bus.publish("t", None)
    assert seen == ["first", "first", "late"]


def test_unsubscribe_missing_is_noop():
    bus = EventBus()
    bus.unsubscribe("t", lambda payload: None)
    assert bus.handlers("t") == 0


def test_order_preserved():
    bus = EventBus()
    bus.subscribe("t", lambda payload: "a")
    bus.subscribe("t", lambda payload: "b")
    assert bus.publish("t", None) == ["a", "b"]


def test_unknown_event_returns_empty():
    assert EventBus().publish("nope", 1) == []
