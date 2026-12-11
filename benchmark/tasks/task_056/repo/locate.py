"""两阶段定位：文献分 = 段内最高分 + DOC_W × 标题摘要分，再在文献内取段落 argmax。"""
from bm25 import BM25
from parsing import focus, tokenize

DOC_W = 0.2
CAND_K = 100
CTX = 3


class Locator:
    def __init__(self, units, doc_text, doc_pos):
        self.units = units
        self.bm25 = BM25([tokenize(f"{u[2]} {u[1]} {u[1]}") for u in units])
        self.docbm = BM25([tokenize(t) for t in doc_text])
        self.doc_pos = doc_pos
        self.by_doc = [[] for _ in doc_text]
        for i, (did, _, _) in enumerate(units):
            self.by_doc[doc_pos[did]].append(i)

    def locate(self, statement):
        q = set(tokenize(statement))
        sec = [self.bm25.score_one(q, i) for i in range(self.bm25.N)]
        doc = [
            (max(sec[i] for i in idxs) + DOC_W * self.docbm.score_one(q, p)) if idxs else -1.0
            for p, idxs in enumerate(self.by_doc)
        ]
        p = max(range(len(doc)), key=doc.__getitem__)
        inner = max(self.by_doc[p], key=sec.__getitem__)
        order = sorted(range(len(sec)), key=sec.__getitem__, reverse=True)[:CAND_K]
        ctx = [
            (self.units[i][0], self.units[i][1], focus(self.units[i][2], q))
            for i in order[:CTX]
        ]
        return self.units[inner], ctx
