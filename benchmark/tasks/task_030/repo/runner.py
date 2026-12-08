import csv


def run_items(items, judge, locator, out_path, ckpt_path, workers=4):
    done = {}
    for it in items:
        stmt = it["raw_input"]
        if stmt in done:
            continue
        best, ctx = locator.locate(stmt)
        done[stmt] = {"review_id": best[0], "section_name": best[1],
                      "label": judge.label(stmt, ctx)}
    rows = [{"ID": None, "review_id": r["review_id"], "section_name": r["section_name"],
             "label": r["label"]} for r in done.values()]
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ID", "review_id", "section_name", "label"])
        w.writeheader()
        w.writerows(rows)
    return rows
