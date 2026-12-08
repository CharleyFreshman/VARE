from task_impl import run_fault

class Ctx:
    def __init__(self,verify=True,recover=True,inject_exc=None,verify_exc=None,recover_exc=None):
        self.verify_value=verify; self.recover_value=recover
        self.inject_exc=inject_exc; self.verify_exc=verify_exc; self.recover_exc=recover_exc
        self.log=[]; self.recover_calls=0
    def inject(self,scenario):
        self.log.append('inject')
        if self.inject_exc: raise self.inject_exc
    def verify(self):
        self.log.append('verify')
        if self.verify_exc: raise self.verify_exc
        return self.verify_value
    def recover(self):
        self.log.append('recover'); self.recover_calls+=1
        if self.recover_exc: raise self.recover_exc
        return self.recover_value

def test_success_is_true_and_bool():
    r=run_fault(Ctx(),'PARTITION')
    assert r is True

def test_recover_false_yields_false():
    assert run_fault(Ctx(recover=False),'NODE_DOWN') is False
    c=Ctx(recover=False); run_fault(c,'NODE_DOWN')
    assert c.recover_calls==1 and c.log[-1]=='recover'

def test_recover_exception_yields_false():
    assert run_fault(Ctx(recover_exc=OSError('x')),'NODE_DOWN') is False
    c=Ctx(recover_exc=OSError('x'))
    assert run_fault(c,'NODE_DOWN') is False and c.recover_calls==1

def test_verify_false_or_exception_still_returns_false():
    assert run_fault(Ctx(verify=False),'PARTITION') is False
    assert run_fault(Ctx(verify=0),'PARTITION') is False
    assert run_fault(Ctx(verify_exc=KeyError('x')),'PARTITION') is False

def test_inject_exception_skips_verify():
    c=Ctx(inject_exc=ValueError('x'))
    assert run_fault(c,'PARTITION') is False
    assert c.log==['inject','recover']

def test_recovery_required_even_when_both_fail():
    c=Ctx(verify=False,recover=False)
    assert run_fault(c,'PARTITION') is False
    assert c.log==['inject','verify','recover']

def test_truthy_non_bool_results_accepted():
    assert run_fault(Ctx(verify=[1],recover='ok'),'PARTITION') is True
