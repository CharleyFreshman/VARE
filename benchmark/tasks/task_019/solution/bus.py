class EventBus:
    def __init__(self):
        self._handlers = {}

    def subscribe(self, event, handler):
        self._handlers.setdefault(event, []).append(handler)

    def unsubscribe(self, event, handler):
        handlers = self._handlers.get(event, [])
        if handler in handlers:
            handlers.remove(handler)

    def handlers(self, event):
        return len(self._handlers.get(event, []))

    def publish(self, event, payload):
        results = []
        for handler in list(self._handlers.get(event, [])):
            try:
                results.append(handler(payload))
            except Exception:
                results.append(None)
        return results
