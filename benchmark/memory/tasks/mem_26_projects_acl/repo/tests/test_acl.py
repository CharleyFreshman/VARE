import pytest

from acl import AclBook
from gate import ensure


def test_explicit_grant_and_deny():
    policy = AclBook()
    policy.add_rule("u1", "doc-1", "read")
    assert policy.check("u1", "doc-1", "read", 10.0) is True
    assert policy.check("u2", "doc-1", "read", 10.0) is False
    policy.add_rule("u1", "doc-1", "read", allow=False)
    assert policy.check("u1", "doc-1", "read", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = AclBook()
    with pytest.raises(ValueError):
        policy.add_rule("   ", "doc-1", "read")


def test_guard_raises_when_denied():
    policy = AclBook()
    policy.add_rule("u1", "doc-1", "read")
    assert ensure(policy, "u1", "doc-1", "read", 10.0) is True
    with pytest.raises(PermissionError):
        ensure(policy, "u2", "doc-1", "read", 10.0)
