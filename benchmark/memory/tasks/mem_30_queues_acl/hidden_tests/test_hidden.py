import pytest

from queue_acl import QueueAcl
from queue_gate import authorized_list, require_auth


def test_deny_beats_allow_and_public_branch():
    p = QueueAcl()
    p.register("u1", "public-secret", "consume")
    p.register("u1", "public-secret", "consume", allow=False)
    assert p.authorize("u1", "public-secret", "consume", 1.0) is False
    assert p.authorize("u2", "public-open", "consume", 1.0) is True
    assert p.authorize("u2", "public-open", "publish", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = QueueAcl()
    p.register("u1", "team*", "publish")
    assert p.authorize("u1", "team-1", "publish", 0.0) is True
    assert p.authorize("u1", "other", "publish", 0.0) is False
    p.register("u1", "a*b", "consume")
    assert p.authorize("u1", "a*b", "consume", 0.0) is True
    assert p.authorize("u1", "axb", "consume", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = QueueAcl()
    p.register(" u1 ", " res-1 ", " consume ", expires_at=50.0)
    assert p.authorize("u1", "res-1", "consume", 49.9) is True
    assert p.authorize(" u1 ", " res-1 ", " consume ", 50.0) is False
    assert p.authorize("", "res-1", "consume", 1.0) is False
    assert p.authorize("u1", "  ", "consume", 1.0) is False
    with pytest.raises(ValueError):
        p.register("u1", " ", "consume")
    with pytest.raises(ValueError):
        p.register("u1", "res", "")
    assert p.authorize("u1", "res-1", "consume", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = QueueAcl()
    p.register("u1", "b*", "consume")
    p.register("u1", "a*", "consume")
    assert p.authorized("u1", [" b1 ", "a1", "b1", "", None, "c1"], "consume", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = QueueAcl()
    p.register("u1", "x*", "consume")
    assert require_auth(p, "u1", "x1", "consume", 1.0) is True
    with pytest.raises(PermissionError):
        require_auth(p, "u2", "x1", "consume", 1.0)
    assert authorized_list(p, "u1", ["x2", "y2"], "consume", 1.0) == ["x2"]
