import csv
import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor

FIELDS = ["ID", "review_id", "section_name", "label"]


def _load(ckpt_path):
    done = {}
    if not os.path.exists(ckpt_path):
        return done
    with open(ckpt_path, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
                done[rec["stmt"]] = rec
            except Exception:
                continue
    return done


def run_items(items, judge, locator, out_path, ckpt_path, workers=4):
    done = _load(ckpt_path)
    lock = threading.Lock()

    with open(ckpt_path, "a", encoding="utf-8") as fout:
        def work(stmt):
            with lock:
                if stmt in done:
                    return
            best, ctx = locator.locate(stmt)
            rec = {"stmt": stmt, "review_id": best[0], "section_name": best[1],
                   "label": judge.label(stmt, ctx)}
            with lock:
                done[stmt] = rec
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fout.flush()

        uniq = list(dict.fromkeys(it["raw_input"] for it in items))
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            list(ex.map(work, uniq))

    rows = []
    for it in items:
        rec = done[it["raw_input"]]
        rows.append({"ID": it["ID"], "review_id": rec["review_id"],
                     "section_name": rec["section_name"], "label": rec["label"]})
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return rows
