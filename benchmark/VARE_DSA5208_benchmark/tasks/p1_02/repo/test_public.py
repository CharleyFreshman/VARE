from task_impl import run_fault
class C:
    def __init__(self):self.log=[]
    def inject(self,s):self.log.append('inject')
    def verify(self):self.log.append('verify');return True
    def recover(self):self.log.append('recover');return True
def test_happy():
    c=C();assert run_fault(c,'PARTITION');assert c.log==['inject','verify','recover']
