class MetricCache:
    def __init__(self, ttl=60.0):
        self.ttl = ttl
        self._items = {}

    def _slot(self, project, feed_id, epoch):
        return feed_id

    def get(self, project, feed_id, epoch, now):
        item = self._items.get(self._slot(project, feed_id, epoch))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, project, feed_id, epoch, value, now):
        self._items[self._slot(project, feed_id, epoch)] = (value, now)
        return value
