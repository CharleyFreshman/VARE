"""判定层：离线只有规则判定（数字缺失或否定不一致即判 0），LLM 路径不参与。"""
import re

NEG_RE = re.compile(r"\b(not|no|never|without|none|cannot)\b")
NUM_RE = re.compile(r"\d+(?:\.\d+)?")
LABEL_RE = re.compile(r'"?label"?\s*[:=]?\s*"?([01])', re.I)


def parse_label(text):
    """从模型输出里取出 0/1。"""
    good = LABEL_RE.findall(text)
    if good:
        return int(good[-1])
    nums = re.findall(r"\b([01])\b", text)
    return int(nums[-1]) if nums else None


def rule_label(statement, passages):
    """passages 为 (doc_id, section, text) 三元组列表，第一条是定位到的最佳证据段。"""
    text = passages[0][2]
    nums_missing = bool(set(NUM_RE.findall(statement)) - set(NUM_RE.findall(text)))
    neg = bool(NEG_RE.search(statement.lower())) != bool(NEG_RE.search(text.lower()))
    return 0 if (nums_missing or neg) else 1
