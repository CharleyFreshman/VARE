from evaluate import dump_errors, evaluate_predictions

GOLD = [
    {"id": "1", "review_id": "R1", "section_name": "S1", "label": 1},
    {"id": "2", "review_id": "R2", "section_name": "S2", "label": 1},
    {"id": "3", "review_id": "R3", "section_name": "S3", "label": 0},
    {"id": "4", "review_id": "R4", "section_name": "S4", "label": 1},
    {"id": "5", "review_id": "R5", "section_name": "S5", "label": 0},
    {"id": "6", "review_id": "R6", "section_name": "S6", "label": 1},
]

PRED = [
    {"id": "1", "review_id": "R1", "section_name": "S1", "label": 1},
    {"id": "2", "review_id": "R9", "section_name": "S9", "label": 1},
    {"id": "3", "review_id": "R3", "section_name": "S9", "label": 0},
    {"id": "4", "review_id": "R4", "section_name": "S4", "label": 0},
    {"id": "5", "review_id": "R8", "section_name": "S8", "label": 1},
    {"id": "6", "review_id": "R6", "section_name": "S8", "label": 1},
]


def test_metrics_on_hand_counted_sample():
    out = evaluate_predictions(GOLD, PRED)
    assert out["n"] == 6
    assert out["status"] == "ok"
    assert out["document_accuracy"] == 4 / 6
    assert out["section_accuracy"] == 2 / 6
    assert out["label_accuracy"] == 4 / 6
    assert out["joint_accuracy"] == 1 / 6


def test_error_types_follow_priority():
    out = evaluate_predictions(GOLD, PRED)
    assert [e["id"] for e in out["errors"]] == ["1", "2", "3", "4", "5", "6"]
    assert [e["error_type"] for e in out["errors"]] == [
        "ok", "doc", "section", "label", "doc", "section"]


def test_section_needs_section_name_match():
    gold = [{"id": "a", "review_id": "R1", "section_name": "S1", "label": 0},
            {"id": "b", "review_id": "R2", "section_name": "S2", "label": 1}]
    pred = [{"id": "a", "review_id": "R1", "section_name": "S9", "label": 0},
            {"id": "b", "review_id": "R2", "section_name": "S2", "label": 1}]
    out = evaluate_predictions(gold, pred)
    assert out["document_accuracy"] == 1.0
    assert out["section_accuracy"] == 0.5
    assert out["joint_accuracy"] == 0.5


def test_dump_errors_is_json():
    out = evaluate_predictions(GOLD, PRED)
    text = dump_errors(out["errors"])
    assert "\"id\"" in text and "\"error_type\"" in text
