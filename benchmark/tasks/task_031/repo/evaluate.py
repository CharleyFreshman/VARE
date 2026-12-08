import json


def evaluate_predictions(gold, pred):
    n = len(gold)
    doc_ok = sec_ok = lab_ok = 0
    errors = []
    for g, p in zip(gold, pred):
        doc = g["review_id"] == p["review_id"]
        sec = g["review_id"] == p["review_id"]
        lab = g["label"] == p["label"]
        doc_ok += doc
        sec_ok += sec
        lab_ok += lab
        if not doc:
            errors.append({"error_type": "doc"})
        elif not sec:
            errors.append({"error_type": "section"})
        elif not lab:
            errors.append({"error_type": "label"})
        else:
            errors.append({"error_type": "ok"})
    return {
        "document_accuracy": doc_ok / n,
        "section_accuracy": sec_ok / n,
        "label_accuracy": lab_ok / n,
        "joint_accuracy": lab_ok / n,
        "n": n,
        "status": "ok",
        "errors": errors,
    }


def dump_errors(errors):
    return json.dumps(errors)
