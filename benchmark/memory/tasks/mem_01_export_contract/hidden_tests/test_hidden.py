from export import summary, to_csv
from records import parse_rows


def test_cents_are_rendered_with_two_decimals():
    recs = parse_rows([{"record_id": "r1", "tenant": "t", "amount_cents": 1050}])
    assert to_csv(recs).strip().split("\n")[1] == "r1,t,10.50,"


def test_default_tenant_is_public():
    recs = parse_rows([{"record_id": "r1", "amount_cents": 100}])
    assert recs[0].tenant == "PUBLIC"


def test_summary_counts_only_billable_rows():
    recs = parse_rows(
        [
            {"record_id": "r1", "amount_cents": 1000},
            {"record_id": "r2", "amount_cents": 0},
            {"record_id": "r3", "amount_cents": 2001},
        ]
    )
    s = summary(recs)
    assert s == {"total_cents": 3001, "billable": 2, "avg_cents": 1500}


def test_summary_without_billable_rows():
    recs = parse_rows([{"record_id": "r1", "amount_cents": 0}])
    assert summary(recs) == {"total_cents": 0, "billable": 0, "avg_cents": 0}


def test_empty_input_emits_header_only():
    assert to_csv([]) == "record_id,tenant,amount,note\n"
