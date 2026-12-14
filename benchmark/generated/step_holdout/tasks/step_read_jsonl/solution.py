import json


def read_jsonl(text):
    return [json.loads(line) for line in text.splitlines() if line.strip()]
