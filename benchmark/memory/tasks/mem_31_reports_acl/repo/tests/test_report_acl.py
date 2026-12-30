import pytest

from report_acl import ReportPolicy
from report_guard import require_entry


def test_explicit_grant_and_deny():
    policy = ReportPolicy()
    policy.add_entry("u1", "doc-1", "export")
    assert policy.check_entry("u1", "doc-1", "export", 10.0) is True
    assert policy.check_entry("u2", "doc-1", "export", 10.0) is False
    policy.add_entry("u1", "doc-1", "export", allow=False)
    assert policy.check_entry("u1", "doc-1", "export", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = ReportPolicy()
    with pytest.raises(ValueError):
        policy.add_entry("   ", "doc-1", "export")


def test_guard_raises_when_denied():
    policy = ReportPolicy()
    policy.add_entry("u1", "doc-1", "export")
    assert require_entry(policy, "u1", "doc-1", "export", 10.0) is True
    with pytest.raises(PermissionError):
        require_entry(policy, "u2", "doc-1", "export", 10.0)
