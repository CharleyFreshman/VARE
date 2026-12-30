from collections import OrderedDict


class PriceCache:
    def __init__(self, ttl=60.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._prices = OrderedDict()

    def _slot(self, seller, sku_feed, price_ver):
        return (seller, sku_feed, price_ver)

    def get(self, seller, sku_feed, price_ver, now):
        _slot = self._slot(seller, sku_feed, price_ver)
        item = self._prices.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._prices.move_to_end(_slot)
        return value

    def put(self, seller, sku_feed, price_ver, value, now):
        _slot = self._slot(seller, sku_feed, price_ver)
        self._prices[_slot] = (value, now)
        self._prices.move_to_end(_slot)
        self._shrink(now)
        return value

    def _shrink(self, now):
        if self.max_entries is None:
            return
        while len(self._prices) > self.max_entries:
            victim = None
            for _slot, (_, stamp) in self._prices.items():
                if now - stamp > self.ttl:
                    victim = _slot
                    break
            if victim is None:
                victim = next(iter(self._prices))
            del self._prices[victim]

    def clear_scope(self, seller, sku_feed):
        doomed = [k for k in self._prices if k[0] == seller and k[1] == sku_feed]
        for _slot in doomed:
            del self._prices[_slot]
        return len(doomed)
