"""Regression tests for the W2H, W2A, W2C and W3 compact CSV exports and markdown links."""
import re
from pathlib import Path

import pytest

from tools import study_v4_recount as sv4


def test_w2h_helicopter_blind_counts_and_validation():
    rows = sv4.read_csv(sv4.HELI_CSV)
    out = sv4.summarize_helicopter(rows)
    assert out["v4_verdict"] == {
        "derived": {"pass": 2},
        "informed": {"pass": 14},
        "plain": {"fail": 12, "pass": 2},
        "withheld": {"fail": 14},
    }
    assert out["v3_verdict"] == {
        "derived": {"inconclusive": 2},
        "informed": {"inconclusive": 14},
        "plain": {"fail": 1, "inconclusive": 13},
        "withheld": {"fail": 14},
    }
    # Every withheld failure is F0; every plain failure is F2.
    assert all(r["v4_F0"] == "fail" for r in rows if r["condition"] == "withheld")
    assert sum(r["v4_F2"] == "fail" for r in rows if r["condition"] == "plain") == 12
    with pytest.raises(ValueError):
        sv4.summarize_helicopter(rows[:-1])


def test_w2a_rover_transfer_counts_and_validation():
    rows = sv4.read_csv(sv4.ROVER_TRANSFER_CSV)
    fams, archived = sv4.summarize_rover_transfer(rows)
    assert fams["D"] == {"n": 16, "v4_pass": 2, "v2_four_tests_pass": 4, "speed_pass": 8}
    assert fams["B"] == {"n": 16, "v4_pass": 0, "v2_four_tests_pass": 16, "speed_pass": 0}
    assert fams["informed"]["v4_pass"] == 10
    assert fams["informed"]["v2_four_tests_pass"] == 110
    assert fams["plain"]["v4_pass"] == 19
    assert fams["withheld"]["v4_pass"] == 9
    assert archived == {
        "cases": 336,
        "v4_pass": 38,
        "v2_four_tests_pass": 148,
        "arms": 42,
        "zero_pass_arms": 28,
    }
    with pytest.raises(ValueError):
        sv4.summarize_rover_transfer(rows[:-1])


def test_w2c_and_w3_pilot_families_counts_and_validation():
    rows = sv4.read_csv(sv4.PILOT_CSV)
    cells = sv4.summarize_pilot_families(rows)

    # W2C APC (6-test vs 4-test secondary)
    for size in ("full", "tabletop"):
        assert cells[("W2C", "ai_apc_ugv", size, "D")]["c2_c8_pass"] == 0
        assert cells[("W2C", "ai_apc_ugv", size, "B")]["c2_c8_pass"] == 2
        assert cells[("W2C", "ai_apc_ugv", size, "gem:A")]["c2_c8_pass"] == 0
        assert cells[("W2C", "ai_apc_ugv", size, "gem:A")]["apc4_c2_c8_pass"] == 7
        assert cells[("W2C", "ai_apc_ugv", size, "gpt:A")]["apc4_c2_c8_pass"] == 7

    # W2C Loader & Enforcer Biped
    for size in ("full", "tabletop"):
        assert (cells[("W2C", "ai_loader_crane", size, "D")]["c1"],
                cells[("W2C", "ai_loader_crane", size, "D")]["c2_c8_pass"]) == (1, 7)
        assert (cells[("W2C", "ai_biped_enforcer", size, "D")]["c1"],
                cells[("W2C", "ai_biped_enforcer", size, "D")]["c2_c8_pass"]) == (1, 4)
    assert cells[("W2C", "ai_biped_enforcer", "full", "gem:A")]["c2_c8_pass"] == 6
    assert cells[("W2C", "ai_biped_enforcer", "tabletop", "gem:A")]["c2_c8_pass"] == 0

    # W3 two-biped replication: D1 static fails dynamically
    for size in ("full", "tabletop"):
        assert cells[("W3", "alien_humanoid", size, "D")]["c2_c8_pass"] == 1
        assert cells[("W3", "clockwork_guardian", size, "D")]["c2_c8_pass"] == 0
        assert cells[("W3", "alien_humanoid", size, "gem:W")]["c2_c8_pass"] == 0
    assert cells[("W3", "alien_humanoid", "full", "gem:A")]["c2_c8_pass"] == 6
    assert cells[("W3", "clockwork_guardian", "full", "gem:A")]["c2_c8_pass"] == 2

    with pytest.raises(ValueError):
        sv4.summarize_pilot_families(rows + rows[:1])


def test_markdown_local_links_and_images_resolve():
    root = sv4.ROOT
    md_files = [root / "README.md", *sorted((root / "docs").glob("*.md"))]
    link_re = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)|<img[^>]+src="([^"]+)"')
    missing = []
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        for m in link_re.finditer(text):
            target = (m.group(1) or m.group(2)).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel = target.split("#", 1)[0]
            if not rel:
                continue
            resolved = (md.parent / rel).resolve()
            if not resolved.exists():
                missing.append((str(md.relative_to(root)), target))
    assert not missing, f"Broken local links/images: {missing}"
