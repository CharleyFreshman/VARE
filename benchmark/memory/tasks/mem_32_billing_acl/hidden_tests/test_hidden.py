import pytest

from billing_acl import BillingAcl
from billing_guard import decide_list, require_decide


def test_deny_beats_allow_and_public_branch():
    p = BillingAcl()
    p.append("u1", "catalog/secret", "inspect")
    p.append("u1", "catalog/secret", "inspect", allow=False)
    assert p.decide("u1", "catalog/secret", "inspect", 1.0) is False
    assert p.decide("u2", "catalog/open", "inspect", 1.0) is True
    assert p.decide("u2", "catalog/open", "update", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = BillingAcl()
    p.append("u1", "team*", "update")
    assert p.decide("u1", "team-1", "update", 0.0) is True
    assert p.decide("u1", "other", "update", 0.0) is False
    p.append("u1", "a*b", "inspect")
    assert p.decide("u1", "a*b", "inspect", 0.0) is True
    assert p.decide("u1", "axb", "inspect", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = BillingAcl()
    p.append(" u1 ", " res-1 ", " inspect ", expires_at=50.0)
    assert p.decide("u1", "res-1", "inspect", 49.9) is True
    assert p.decide(" u1 ", " res-1 ", " inspect ", 50.0) is False
    assert p.decide("", "res-1", "inspect", 1.0) is False
    assert p.decide("u1", "  ", "inspect", 1.0) is False
    with pytest.raises(ValueError):
        p.append("u1", " ", "inspect")
    with pytest.raises(ValueError):
        p.append("u1", "res", "")
    assert p.decide("u1", "res-1", "inspect", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = BillingAcl()
    p.append("u1", "b*", "inspect")
    p.append("u1", "a*", "inspect")
    assert p.decide_many("u1", [" b1 ", "a1", "b1", "", None, "c1"], "inspect", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = BillingAcl()
    p.append("u1", "x*", "inspect")
    assert require_decide(p, "u1", "x1", "inspect", 1.0) is True
    with pytest.raises(PermissionError):
        require_decide(p, "u2", "x1", "inspect", 1.0)
    assert decide_list(p, "u1", ["x2", "y2"], "inspect", 1.0) == ["x2"]
