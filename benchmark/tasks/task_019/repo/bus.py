class EventBus:
    def __init__(self):
        self._handlers = {}

    def subscribe(self, event, handler):
        self._handlers.setdefault(event, []).append(handler)

    def unsubscribe(self, event, handler):
        self._handlers.get(event, []).remove(handler)

    def handlers(self, event):
        return len(self._handlers.get(event, []))

    def publish(self, event, payload):
        results = []
        for handler in self._handlers.get(event, []):
            results.append(handler(payload))
        return results
