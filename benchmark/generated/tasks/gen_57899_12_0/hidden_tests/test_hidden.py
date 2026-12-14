from impl import StateMachine

def test_start_from_idle():
    sm = StateMachine()
    sm.handle('start')
    assert sm.get_state() == 'running'

def test_pause_from_idle_no_change():
    sm = StateMachine()
    sm.handle('pause')
    assert sm.get_state() == 'idle'

def test_multiple_resumes():
    sm = StateMachine()
    sm.handle('start')
    sm.handle('pause')
    sm.handle('resume')
    sm.handle('resume')
    assert sm.get_state() == 'running'