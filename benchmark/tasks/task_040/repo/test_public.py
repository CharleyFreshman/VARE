from task_impl import run_fault

class Ctx:
    def __init__(self,verify=True,recover=True,inject_exc=None,verify_exc=None,recover_exc=None):
        self.verify_value=verify; self.recover_value=recover
        self.inject_exc=inject_exc; self.verify_exc=verify_exc; self.recover_exc=recover_exc
        self.log=[]; self.scenarios=[]
    def inject(self,scenario):
        self.log.append('inject'); self.scenarios.append(scenario)
        if self.inject_exc: raise self.inject_exc
    def verify(self):
        self.log.append('verify')
        if self.verify_exc: raise self.verify_exc
        return self.verify_value
    def recover(self):
        self.log.append('recover')
        if self.recover_exc: raise self.recover_exc
        return self.recover_value

def test_happy_path_calls_all_three_in_order():
    c=Ctx()
    assert run_fault(c,'PARTITION') is True
    assert c.log==['inject','verify','recover']
    assert c.scenarios==['PARTITION']

def test_recovery_failure_must_not_report_success():
    assert run_fault(Ctx(recover=False),'NODE_DOWN') is False
    assert run_fault(Ctx(recover_exc=RuntimeError('recover broke')),'NODE_DOWN') is False
    c=Ctx(recover=False)
    run_fault(c,'NODE_DOWN')
    assert c.log==['inject','verify','recover']

def test_verify_failure_still_recovers():
    assert run_fault(Ctx(verify=False),'PARTITION') is False
    assert run_fault(Ctx(verify_exc=RuntimeError('verify broke')),'PARTITION') is False
    c=Ctx(verify_exc=RuntimeError('x'))
    run_fault(c,'PARTITION')
    assert c.log==['inject','verify','recover']

def test_inject_failure_skips_verify_but_recovers():
    c=Ctx(inject_exc=RuntimeError('inject broke'))
    assert run_fault(c,'PARTITION') is False
    assert c.log==['inject','recover']
