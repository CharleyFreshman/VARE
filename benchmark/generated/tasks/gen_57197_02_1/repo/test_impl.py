import unittest
from impl import LRUCache

class TestLRUCache(unittest.TestCase):
    def test_lru_eviction_order(self):
        cache = LRUCache(2)
        cache.put(1, 1)
        cache.put(2, 2)
        cache.get(1)  # 访问键1，应该将其移到最近使用位置
        cache.put(3, 3)  # 缓存满，应该淘汰键2（LRU），而不是键1
        self.assertEqual(cache.get(1), 1)  # 键1应该仍在缓存中
        self.assertEqual(cache.get(2), -1)  # 键2应该已被淘汰
        self.assertEqual(cache.get(3), 3)  # 键3应该在缓存中

if __name__ == '__main__':
    unittest.main()