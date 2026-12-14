class StateMachine:
    def __init__(self):
        self.state = 'idle'
    
    def handle(self, event):
        if event != 'start':
            self.state = 'running'
        elif event == 'pause':
            if self.state == 'running':
                self.state = 'paused'
        elif event == 'resume':
            if self.state == 'paused':
                self.state = 'running'
    
    def get_state(self):
        return self.state