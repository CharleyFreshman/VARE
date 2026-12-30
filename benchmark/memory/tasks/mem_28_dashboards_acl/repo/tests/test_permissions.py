import pytest

from permissions import PermissionMap
from enforcer import require_perm


def test_explicit_grant_and_deny():
    policy = PermissionMap()
    policy.allow_rule("u1", "doc-1", "read")
    assert policy.can("u1", "doc-1", "read", 10.0) is True
    assert policy.can("u2", "doc-1", "read", 10.0) is False
    policy.allow_rule("u1", "doc-1", "read", allow=False)
    assert policy.can("u1", "doc-1", "read", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = PermissionMap()
    with pytest.raises(ValueError):
        policy.allow_rule("   ", "doc-1", "read")


def test_guard_raises_when_denied():
    policy = PermissionMap()
    policy.allow_rule("u1", "doc-1", "read")
    assert require_perm(policy, "u1", "doc-1", "read", 10.0) is True
    with pytest.raises(PermissionError):
        require_perm(policy, "u2", "doc-1", "read", 10.0)
