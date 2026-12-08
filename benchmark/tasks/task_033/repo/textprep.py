import re

HOMOGLYPHS = {
    "а": "a",
    "ɑ": "a",
    "е": "e",
    "і": "i",
    "ɪ": "i",
    "о": "o",
    "υ": "u",
    "μ": "u",
    "с": "c",
    "ѕ": "s",
    "ʐ": "z",
    "п": "n",
    "м": "m",
    "ω": "w",
    "ӏ": "l",
}

ZERO_WIDTH = "\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
DROP = re.compile(r"[^a-zA-Z\s.,!?;:\-()" + ZERO_WIDTH + "]")


def preprocess_text(text, max_words=512, keep_head=256, keep_tail=256):
    words = str(text).split()
    if len(words) > max_words:
        words = words[:keep_head] + words[-keep_tail:]
    joined = " ".join(words)
    for src, dst in HOMOGLYPHS.items():
        joined = joined.replace(src, dst)
    return DROP.sub("", joined).lower().strip()
