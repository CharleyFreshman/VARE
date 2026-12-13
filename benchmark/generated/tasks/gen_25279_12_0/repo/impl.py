class StateMachine:
    def __init__(self):
        self.state = 0
        self.events = []
    
    def add_event(self, event):
        self.events.append(event)
    
    def process(self):
        result = []
        for e in self.events:
            if e != 'A':
                self.state = 1
            elif e == 'B':
                self.state = 2
            elif e == 'C':
                self.state = 3
            result.append(self.state)
        return result
