import json


class Ledger:
    def __init__(self, path):
        self.path = path
        self._records = []

    def append(self, record):
        self._records.append(dict(record))
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._records, f, ensure_ascii=False)

    def records(self):
        return list(self._records)

    def find(self, run_id):
        for record in self._records:
            if record.get("run_id") == run_id:
                return record
        return None
