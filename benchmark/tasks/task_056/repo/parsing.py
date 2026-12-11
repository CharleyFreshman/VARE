"""语料解析：把 CSV 的 full_text 还原成 (doc_id, section, text) 单元。"""
import ast
import csv
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")


def parse_full_text(ft):
    try:
        d = ast.literal_eval(ft)
    except (ValueError, SyntaxError):
        return []
    names = d.get("section_name") or []
    paras = d.get("paragraphs") or []
    out = []
    for i, name in enumerate(names):
        p = paras[i + 1] if i + 1 < len(paras) else []
        text = " ".join(p) if isinstance(p, list) else str(p or "")
        if name and text.strip():
            out.append((name, text))
    return out


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def focus(text, q, max_sent=2, max_len=600):
    """取与查询词重合最高的句子，压缩判定上下文。"""
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(sents) <= max_sent:
        return text[:max_len]
    pick = sorted(
        sorted(range(len(sents)), key=lambda i: -len(q & set(tokenize(sents[i]))))[:max_sent]
    )
    out = " ".join(sents[i] for i in pick)
    return out if len(out) <= max_len else out[:max_len]


def load_corpus(path):
    units = []      # (doc_id, section_name, text)
    doc_text = []   # 标题 + 摘要，按文献出现顺序
    doc_pos = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            doc_pos[r["id"]] = len(doc_text)
            doc_text.append(f'{r["title"]} {r["abstract"]}')
            for name, text in parse_full_text(r["full_text"]):
                units.append((r["id"], name, text))
    return units, doc_text, doc_pos
