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
    "I": "l",
}

STRIP = re.compile(r"[^a-zA-Z\s.,!?;:\-()]")


def preprocess_text(text, max_words=512, keep_head=256, keep_tail=256):
    text = str(text)
    for src, dst in HOMOGLYPHS.items():
        text = text.replace(src, dst)
    words = STRIP.sub(" ", text).split()
    if len(words) > max_words:
        words = words[:keep_head] + words[-keep_tail:]
    return " ".join(words).lower()
