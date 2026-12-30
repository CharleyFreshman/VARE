import pytest

from billing_acl import BillingAcl
from billing_guard import require_decide


def test_explicit_grant_and_deny():
    policy = BillingAcl()
    policy.append("u1", "doc-1", "inspect")
    assert policy.decide("u1", "doc-1", "inspect", 10.0) is True
    assert policy.decide("u2", "doc-1", "inspect", 10.0) is False
    policy.append("u1", "doc-1", "inspect", allow=False)
    assert policy.decide("u1", "doc-1", "inspect", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = BillingAcl()
    with pytest.raises(ValueError):
        policy.append("   ", "doc-1", "inspect")


def test_guard_raises_when_denied():
    policy = BillingAcl()
    policy.append("u1", "doc-1", "inspect")
    assert require_decide(policy, "u1", "doc-1", "inspect", 10.0) is True
    with pytest.raises(PermissionError):
        require_decide(policy, "u2", "doc-1", "inspect", 10.0)
