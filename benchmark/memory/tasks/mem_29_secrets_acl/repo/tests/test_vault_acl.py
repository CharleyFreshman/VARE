import pytest

from vault_acl import VaultPolicy
from vault_guard import require_access


def test_explicit_grant_and_deny():
    policy = VaultPolicy()
    policy.add_policy("u1", "doc-1", "read")
    assert policy.check_access("u1", "doc-1", "read", 10.0) is True
    assert policy.check_access("u2", "doc-1", "read", 10.0) is False
    policy.add_policy("u1", "doc-1", "read", allow=False)
    assert policy.check_access("u1", "doc-1", "read", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = VaultPolicy()
    with pytest.raises(ValueError):
        policy.add_policy("   ", "doc-1", "read")


def test_guard_raises_when_denied():
    policy = VaultPolicy()
    policy.add_policy("u1", "doc-1", "read")
    assert require_access(policy, "u1", "doc-1", "read", 10.0) is True
    with pytest.raises(PermissionError):
        require_access(policy, "u2", "doc-1", "read", 10.0)
