import pytest

from grants import GrantTable
from checker import visible_list, assert_allowed


def test_deny_beats_allow_and_public_branch():
    p = GrantTable()
    p.grant("u1", "shared/secret", "read")
    p.grant("u1", "shared/secret", "read", allow=False)
    assert p.verify("u1", "shared/secret", "read", 1.0) is False
    assert p.verify("u2", "shared/open", "read", 1.0) is True
    assert p.verify("u2", "shared/open", "write", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = GrantTable()
    p.grant("u1", "team*", "write")
    assert p.verify("u1", "team-1", "write", 0.0) is True
    assert p.verify("u1", "other", "write", 0.0) is False
    p.grant("u1", "a*b", "read")
    assert p.verify("u1", "a*b", "read", 0.0) is True
    assert p.verify("u1", "axb", "read", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = GrantTable()
    p.grant(" u1 ", " res-1 ", " read ", expires_at=50.0)
    assert p.verify("u1", "res-1", "read", 49.9) is True
    assert p.verify(" u1 ", " res-1 ", " read ", 50.0) is False
    assert p.verify("", "res-1", "read", 1.0) is False
    assert p.verify("u1", "  ", "read", 1.0) is False
    with pytest.raises(ValueError):
        p.grant("u1", " ", "read")
    with pytest.raises(ValueError):
        p.grant("u1", "res", "")
    assert p.verify("u1", "res-1", "read", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = GrantTable()
    p.grant("u1", "b*", "read")
    p.grant("u1", "a*", "read")
    assert p.visible("u1", [" b1 ", "a1", "b1", "", None, "c1"], "read", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = GrantTable()
    p.grant("u1", "x*", "read")
    assert assert_allowed(p, "u1", "x1", "read", 1.0) is True
    with pytest.raises(PermissionError):
        assert_allowed(p, "u2", "x1", "read", 1.0)
    assert visible_list(p, "u1", ["x2", "y2"], "read", 1.0) == ["x2"]
