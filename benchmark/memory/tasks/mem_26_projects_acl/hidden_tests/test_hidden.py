import pytest

from acl import AclBook
from gate import allowed_list, ensure


def test_deny_beats_allow_and_public_branch():
    p = AclBook()
    p.add_rule("u1", "open/secret", "read")
    p.add_rule("u1", "open/secret", "read", allow=False)
    assert p.check("u1", "open/secret", "read", 1.0) is False
    assert p.check("u2", "open/open", "read", 1.0) is True
    assert p.check("u2", "open/open", "write", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = AclBook()
    p.add_rule("u1", "team*", "write")
    assert p.check("u1", "team-1", "write", 0.0) is True
    assert p.check("u1", "other", "write", 0.0) is False
    p.add_rule("u1", "a*b", "read")
    assert p.check("u1", "a*b", "read", 0.0) is True
    assert p.check("u1", "axb", "read", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = AclBook()
    p.add_rule(" u1 ", " res-1 ", " read ", expires_at=50.0)
    assert p.check("u1", "res-1", "read", 49.9) is True
    assert p.check(" u1 ", " res-1 ", " read ", 50.0) is False
    assert p.check("", "res-1", "read", 1.0) is False
    assert p.check("u1", "  ", "read", 1.0) is False
    with pytest.raises(ValueError):
        p.add_rule("u1", " ", "read")
    with pytest.raises(ValueError):
        p.add_rule("u1", "res", "")
    assert p.check("u1", "res-1", "read", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = AclBook()
    p.add_rule("u1", "b*", "read")
    p.add_rule("u1", "a*", "read")
    assert p.allowed("u1", [" b1 ", "a1", "b1", "", None, "c1"], "read", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = AclBook()
    p.add_rule("u1", "x*", "read")
    assert ensure(p, "u1", "x1", "read", 1.0) is True
    with pytest.raises(PermissionError):
        ensure(p, "u2", "x1", "read", 1.0)
    assert allowed_list(p, "u1", ["x2", "y2"], "read", 1.0) == ["x2"]
