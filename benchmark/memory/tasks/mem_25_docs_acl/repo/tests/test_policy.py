import pytest

from policy import AccessPolicy
from guard import require


def test_explicit_grant_and_deny():
    policy = AccessPolicy()
    policy.add_grant("u1", "doc-1", "view")
    assert policy.check("u1", "doc-1", "view", 10.0) is True
    assert policy.check("u2", "doc-1", "view", 10.0) is False
    policy.add_grant("u1", "doc-1", "view", allow=False)
    assert policy.check("u1", "doc-1", "view", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = AccessPolicy()
    with pytest.raises(ValueError):
        policy.add_grant("   ", "doc-1", "view")


def test_guard_raises_when_denied():
    policy = AccessPolicy()
    policy.add_grant("u1", "doc-1", "view")
    assert require(policy, "u1", "doc-1", "view", 10.0) is True
    with pytest.raises(PermissionError):
        require(policy, "u2", "doc-1", "view", 10.0)
