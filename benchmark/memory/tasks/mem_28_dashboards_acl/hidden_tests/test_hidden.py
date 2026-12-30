import pytest

from permissions import PermissionMap
from enforcer import filter_can, require_perm


def test_deny_beats_allow_and_public_branch():
    p = PermissionMap()
    p.allow_rule("u1", "pub/secret", "read")
    p.allow_rule("u1", "pub/secret", "read", allow=False)
    assert p.can("u1", "pub/secret", "read", 1.0) is False
    assert p.can("u2", "pub/open", "read", 1.0) is True
    assert p.can("u2", "pub/open", "manage", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = PermissionMap()
    p.allow_rule("u1", "team*", "manage")
    assert p.can("u1", "team-1", "manage", 0.0) is True
    assert p.can("u1", "other", "manage", 0.0) is False
    p.allow_rule("u1", "a*b", "read")
    assert p.can("u1", "a*b", "read", 0.0) is True
    assert p.can("u1", "axb", "read", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = PermissionMap()
    p.allow_rule(" u1 ", " res-1 ", " read ", expires_at=50.0)
    assert p.can("u1", "res-1", "read", 49.9) is True
    assert p.can(" u1 ", " res-1 ", " read ", 50.0) is False
    assert p.can("", "res-1", "read", 1.0) is False
    assert p.can("u1", "  ", "read", 1.0) is False
    with pytest.raises(ValueError):
        p.allow_rule("u1", " ", "read")
    with pytest.raises(ValueError):
        p.allow_rule("u1", "res", "")
    assert p.can("u1", "res-1", "read", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = PermissionMap()
    p.allow_rule("u1", "b*", "read")
    p.allow_rule("u1", "a*", "read")
    assert p.list_can("u1", [" b1 ", "a1", "b1", "", None, "c1"], "read", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = PermissionMap()
    p.allow_rule("u1", "x*", "read")
    assert require_perm(p, "u1", "x1", "read", 1.0) is True
    with pytest.raises(PermissionError):
        require_perm(p, "u2", "x1", "read", 1.0)
    assert filter_can(p, "u1", ["x2", "y2"], "read", 1.0) == ["x2"]
