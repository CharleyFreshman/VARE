import pytest

from grants import GrantTable
from checker import assert_allowed


def test_explicit_grant_and_deny():
    policy = GrantTable()
    policy.grant("u1", "doc-1", "read")
    assert policy.verify("u1", "doc-1", "read", 10.0) is True
    assert policy.verify("u2", "doc-1", "read", 10.0) is False
    policy.grant("u1", "doc-1", "read", allow=False)
    assert policy.verify("u1", "doc-1", "read", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = GrantTable()
    with pytest.raises(ValueError):
        policy.grant("   ", "doc-1", "read")


def test_guard_raises_when_denied():
    policy = GrantTable()
    policy.grant("u1", "doc-1", "read")
    assert assert_allowed(policy, "u1", "doc-1", "read", 10.0) is True
    with pytest.raises(PermissionError):
        assert_allowed(policy, "u2", "doc-1", "read", 10.0)
