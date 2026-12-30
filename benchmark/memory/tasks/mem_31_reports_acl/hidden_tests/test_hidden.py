import pytest

from report_acl import ReportPolicy
from report_guard import filter_entries, require_entry


def test_deny_beats_allow_and_public_branch():
    p = ReportPolicy()
    p.add_entry("u1", "commons/secret", "export")
    p.add_entry("u1", "commons/secret", "export", allow=False)
    assert p.check_entry("u1", "commons/secret", "export", 1.0) is False
    assert p.check_entry("u2", "commons/open", "export", 1.0) is True
    assert p.check_entry("u2", "commons/open", "edit", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = ReportPolicy()
    p.add_entry("u1", "team*", "edit")
    assert p.check_entry("u1", "team-1", "edit", 0.0) is True
    assert p.check_entry("u1", "other", "edit", 0.0) is False
    p.add_entry("u1", "a*b", "export")
    assert p.check_entry("u1", "a*b", "export", 0.0) is True
    assert p.check_entry("u1", "axb", "export", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = ReportPolicy()
    p.add_entry(" u1 ", " res-1 ", " export ", expires_at=50.0)
    assert p.check_entry("u1", "res-1", "export", 49.9) is True
    assert p.check_entry(" u1 ", " res-1 ", " export ", 50.0) is False
    assert p.check_entry("", "res-1", "export", 1.0) is False
    assert p.check_entry("u1", "  ", "export", 1.0) is False
    with pytest.raises(ValueError):
        p.add_entry("u1", " ", "export")
    with pytest.raises(ValueError):
        p.add_entry("u1", "res", "")
    assert p.check_entry("u1", "res-1", "export", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = ReportPolicy()
    p.add_entry("u1", "b*", "export")
    p.add_entry("u1", "a*", "export")
    assert p.entries_allowed("u1", [" b1 ", "a1", "b1", "", None, "c1"], "export", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = ReportPolicy()
    p.add_entry("u1", "x*", "export")
    assert require_entry(p, "u1", "x1", "export", 1.0) is True
    with pytest.raises(PermissionError):
        require_entry(p, "u2", "x1", "export", 1.0)
    assert filter_entries(p, "u1", ["x2", "y2"], "export", 1.0) == ["x2"]
