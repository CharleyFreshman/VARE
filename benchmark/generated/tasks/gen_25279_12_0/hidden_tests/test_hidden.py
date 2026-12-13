from impl import StateMachine

def test_single_event():
    sm = StateMachine()
    sm.add_event('B')
    result = sm.process()
    assert result == [2]

def test_repeated_events():
    sm = StateMachine()
    sm.add_event('A')
    sm.add_event('A')
    sm.add_event('C')
    result = sm.process()
    assert result == [1, 1, 3]

def test_empty_events():
    sm = StateMachine()
    result = sm.process()
    assert result == []

def test_unknown_event():
    sm = StateMachine()
    sm.add_event('X')
    result = sm.process()
    assert result == [0]
