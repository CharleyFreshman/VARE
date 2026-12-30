import pytest

from queue_acl import QueueAcl
from queue_gate import require_auth


def test_explicit_grant_and_deny():
    policy = QueueAcl()
    policy.register("u1", "doc-1", "consume")
    assert policy.authorize("u1", "doc-1", "consume", 10.0) is True
    assert policy.authorize("u2", "doc-1", "consume", 10.0) is False
    policy.register("u1", "doc-1", "consume", allow=False)
    assert policy.authorize("u1", "doc-1", "consume", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = QueueAcl()
    with pytest.raises(ValueError):
        policy.register("   ", "doc-1", "consume")


def test_guard_raises_when_denied():
    policy = QueueAcl()
    policy.register("u1", "doc-1", "consume")
    assert require_auth(policy, "u1", "doc-1", "consume", 10.0) is True
    with pytest.raises(PermissionError):
        require_auth(policy, "u2", "doc-1", "consume", 10.0)
