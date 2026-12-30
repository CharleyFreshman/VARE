class ThemeCache:
    def __init__(self, ttl=30.0):
        self.ttl = ttl
        self._entries = {}

    def _slot(self, app, stage, build):
        return stage

    def get(self, app, stage, build, now):
        item = self._entries.get(self._slot(app, stage, build))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, app, stage, build, value, now):
        self._entries[self._slot(app, stage, build)] = (value, now)
        return value
