from task_impl import run_fault
class C:
    def __init__(self,fail):self.fail=fail;self.log=[]
    def inject(self,s):self.log.append('inject');
    def verify(self):self.log.append('verify');return True
    def recover(self):self.log.append('recover');return self.fail!='recover'
def test_recovery_failure():
    c=C('recover');assert run_fault(c,'NODE_FAILURE') is False;assert c.log[-1]=='recover'
