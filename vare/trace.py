"""轨迹落盘：JSONL 逐事件记录 + result.json 终态快照。"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Iterator


class Trajectory:
    def __init__(self, path: Path, run_id: str) -> None:
        self.path = Path(path)
        self.run_id = run_id
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = self.path.open("a", encoding="utf-8")

    def write(self, record: dict[str, Any]) -> None:
        payload = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **record}
        self._fh.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self._fh.flush()

    def write_result(self, data: dict[str, Any]) -> None:
        target = self.path.parent / "result.json"
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def write_config(self, data: dict[str, Any]) -> None:
        target = self.path.parent / "config.json"
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def close(self) -> None:
        self._fh.close()

    def __enter__(self) -> "Trajectory":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def read_trajectory(path: Path) -> Iterator[dict[str, Any]]:
    with Path(path).open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)
