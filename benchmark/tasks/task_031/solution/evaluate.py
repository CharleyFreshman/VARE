import json


def _index(rows, name):
    idx = {}
    for row in rows:
        key = row.get("id")
        if key in idx:
            raise ValueError(f"{name} 中 id 重复: {key!r}")
        idx[key] = row
    return idx


def _label(row, name):
    value = row.get("label")
    if isinstance(value, bool) or not isinstance(value, int) or value not in (0, 1):
        raise ValueError(f"{name} 中 id={row.get('id')!r} 的 label 非法: {value!r}")
    return value


def evaluate_predictions(gold, pred):
    gold_idx = _index(gold, "gold")
    pred_idx = _index(pred, "pred")
    if set(gold_idx) != set(pred_idx):
        raise ValueError("gold 与 pred 的 id 集合不一致")
    n = len(gold_idx)
    if n == 0:
        return {"document_accuracy": 0.0, "section_accuracy": 0.0, "label_accuracy": 0.0,
                "joint_accuracy": 0.0, "n": 0, "status": "empty", "errors": []}
    doc_ok = sec_ok = lab_ok = joint_ok = 0
    errors = []
    for key, g in gold_idx.items():
        p = pred_idx[key]
        gl, pl = _label(g, "gold"), _label(p, "pred")
        doc = g["review_id"] == p["review_id"]
        sec = doc and g["section_name"] == p["section_name"]
        lab = gl == pl
        joint = doc and sec and lab
        doc_ok += doc
        sec_ok += sec
        lab_ok += lab
        joint_ok += joint
        if doc and sec and lab:
            kind = "ok"
        elif not doc:
            kind = "doc"
        elif not sec:
            kind = "section"
        else:
            kind = "label"
        errors.append({"id": key, "error_type": kind})
    return {
        "document_accuracy": doc_ok / n,
        "section_accuracy": sec_ok / n,
        "label_accuracy": lab_ok / n,
        "joint_accuracy": joint_ok / n,
        "n": n,
        "status": "ok",
        "errors": errors,
    }


def dump_errors(errors):
    return json.dumps(errors, ensure_ascii=False)
