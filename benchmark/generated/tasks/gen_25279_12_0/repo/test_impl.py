from impl import StateMachine

def test_event_order():
    sm = StateMachine()
    sm.add_event('A')
    sm.add_event('B')
    sm.add_event('C')
    result = sm.process()
    assert result == [1, 2, 3], f"Expected [1, 2, 3], got {result}"
