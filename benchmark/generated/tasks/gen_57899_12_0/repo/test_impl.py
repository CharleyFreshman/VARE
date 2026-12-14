from impl import StateMachine

def test_resume_from_paused():
    sm = StateMachine()
    sm.handle('start')
    sm.handle('pause')
    assert sm.get_state() == 'paused'
    sm.handle('resume')
    assert sm.get_state() == 'running'

def test_resume_from_idle_should_stay_idle():
    sm = StateMachine()
    sm.handle('resume')
    assert sm.get_state() == 'idle'