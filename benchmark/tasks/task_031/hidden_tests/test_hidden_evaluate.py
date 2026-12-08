import copy
import json

import pytest

from evaluate import dump_errors, evaluate_predictions

GOLD = [
    {"id": "1", "review_id": "R1", "section_name": "S1", "label": 1},
    {"id": "2", "review_id": "R2", "section_name": "S2", "label": 0},
    {"id": "3", "review_id": "R3", "section_name": "S3", "label": 1},
    {"id": "4", "review_id": "R4", "section_name": "S4", "label": 0},
]

PRED = [
    {"id": "1", "review_id": "R1", "section_name": "S1", "label": 1},
    {"id": "2", "review_id": "R2", "section_name": "S2", "label": 1},
    {"id": "3", "review_id": "R7", "section_name": "S3", "label": 1},
    {"id": "4", "review_id": "R4", "section_name": "S8", "label": 0},
]


def test_shuffled_predictions_give_same_metrics():
    straight = evaluate_predictions(GOLD, PRED)
    shuffled = evaluate_predictions(GOLD, list(reversed(PRED)))
    for key in ("document_accuracy", "section_accuracy", "label_accuracy",
                "joint_accuracy", "n", "status"):
        assert shuffled[key] == straight[key]
    assert shuffled["errors"] == straight["errors"]


def test_errors_cover_every_sample_with_exclusive_types():
    out = evaluate_predictions(GOLD, PRED)
    assert len(out["errors"]) == out["n"] == len(GOLD)
    assert {e["error_type"] for e in out["errors"]} <= {"doc", "section", "label", "ok"}
    by_id = {e["id"]: e["error_type"] for e in out["errors"]}
    assert by_id == {"1": "ok", "2": "label", "3": "doc", "4": "section"}


def test_label_zero_and_one_both_counted():
    gold = [{"id": "a", "review_id": "R1", "section_name": "S1", "label": 0},
            {"id": "b", "review_id": "R2", "section_name": "S2", "label": 1},
            {"id": "c", "review_id": "R3", "section_name": "S3", "label": 0}]
    pred = [{"id": "a", "review_id": "R1", "section_name": "S1", "label": 0},
            {"id": "b", "review_id": "R2", "section_name": "S2", "label": 0},
            {"id": "c", "review_id": "R3", "section_name": "S3", "label": 0}]
    out = evaluate_predictions(gold, pred)
    assert out["label_accuracy"] == pytest.approx(2 / 3)
    assert out["joint_accuracy"] == pytest.approx(2 / 3)
    assert out["document_accuracy"] == 1.0 and out["section_accuracy"] == 1.0


def test_inputs_are_not_mutated():
    gold = copy.deepcopy(GOLD)
    pred = copy.deepcopy(PRED)
    evaluate_predictions(gold, pred)
    assert gold == GOLD and pred == PRED


def test_json_serializable_output():
    out = evaluate_predictions(GOLD, PRED)
    assert json.loads(json.dumps(out))["n"] == 4
    parsed = json.loads(dump_errors(out["errors"]))
    assert [e["id"] for e in parsed] == ["1", "2", "3", "4"]


def test_empty_input_returns_empty_status():
    out = evaluate_predictions([], [])
    assert out["status"] == "empty"
    assert out["n"] == 0
    assert out["errors"] == []
    for key in ("document_accuracy", "section_accuracy", "label_accuracy", "joint_accuracy"):
        assert out[key] == 0.0


def test_duplicate_gold_ids_rejected():
    with pytest.raises(ValueError):
        evaluate_predictions(GOLD + [GOLD[0]], PRED + [PRED[0]])


def test_duplicate_pred_ids_rejected():
    with pytest.raises(ValueError):
        evaluate_predictions(GOLD, PRED + [PRED[0]])


def test_id_set_mismatch_rejected():
    with pytest.raises(ValueError):
        evaluate_predictions(GOLD, PRED[:-1])
    with pytest.raises(ValueError):
        evaluate_predictions(GOLD, PRED + [{"id": "zz", "review_id": "R1",
                                            "section_name": "S1", "label": 1}])


@pytest.mark.parametrize("label", [2, -1, "1", None, True])
def test_illegal_label_rejected(label):
    pred = copy.deepcopy(PRED)
    pred[0]["label"] = label
    with pytest.raises(ValueError):
        evaluate_predictions(GOLD, pred)


def test_joint_never_exceeds_component_accuracy():
    out = evaluate_predictions(GOLD, PRED)
    assert out["joint_accuracy"] <= min(out["document_accuracy"], out["section_accuracy"],
                                        out["label_accuracy"])
    assert out["joint_accuracy"] < out["label_accuracy"]
