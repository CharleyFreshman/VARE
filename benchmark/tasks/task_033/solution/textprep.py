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

ZERO_WIDTH = re.compile("[\u200b\u200c\u200d\u200e\u200f\u202a-\u202e]")
ALLOWED = re.compile(r"[^a-zA-Z0-9\s.,!?;:\-()]")
SPACES = re.compile(r"\s+")


def preprocess_text(text, max_words=512, keep_head=256, keep_tail=256):
    cleaned = ZERO_WIDTH.sub("", str(text))
    for src, dst in HOMOGLYPHS.items():
        cleaned = cleaned.replace(src, dst)
    cleaned = SPACES.sub(" ", ALLOWED.sub("", cleaned)).strip().lower()
    words = cleaned.split(" ") if cleaned else []
    if len(words) > max_words:
        head = words[:keep_head]
        tail = words[-keep_tail:] if keep_tail else []
        words = (head + tail)[:max_words]
    return " ".join(words)
