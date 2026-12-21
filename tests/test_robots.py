"""Regression tests for the Enforcer humanoid proxy, paired dog bound, and offline Claude 5.5 scorer."""
import json
import math

import pytest

from tools import foot_clearance as feet
from tools import robot_checks as rc
from tools.humanoid import SagittalLeg


def test_humanoid_derived_golden_numbers_and_tightness():
    leg = SagittalLeg()
    hip, knee = leg.derive()
    assert hip == [-65.0, 50.0]
    assert knee == [-108.0, 78.6]

    ev = leg.evaluate(hip, knee)
    assert ev["L1"]["verdict"] == "pass"
    assert ev["L3"]["verdict"] == "pass"
    assert ev["peak_mm"] == pytest.approx(2.451, abs=0.005)
    assert ev["peak_mm"] <= leg.TOL * leg.L * 1000.0

    # Shown pose (17.2 deg hip, 78.6 / 130.0 deg knee) vs Sonnet #1 full-box peak.
    pen_derived, pair_derived = leg.pose(17.2, 78.6)
    assert pen_derived == pytest.approx(2.451, abs=0.005)
    assert pair_derived == "shin-thigh"

    pen_sonnet, pair_sonnet = leg.pose(17.2, 130.0)
    assert pen_sonnet == pytest.approx(100.747, abs=0.005)
    assert pair_sonnet == "shin-thigh"

    sonnet1 = leg.evaluate((-45.0, 100.0), (-15.0, 130.0))
    assert sonnet1["L1"]["verdict"] == "fail"
    assert sonnet1["L3"]["verdict"] == "pass"
    assert sonnet1["peak_mm"] == pytest.approx(145.566, abs=0.005)
    assert sonnet1["pair"] == "foot-trunk"

    # Tightness: expanding past the 2-degree trim margin must violate L1 clearance.
    expanded = leg.evaluate(hip, [knee[0], knee[1] + 3.0])
    assert expanded["L1"]["verdict"] == "fail"


def test_trivial_narrow_ranges_fail_reachability():
    # Two-sided rule guard: an over-conservative range near zero cannot trivially pass.
    leg = SagittalLeg()
    tiny = leg.evaluate((-1.0, 1.0), (-1.0, 1.0))
    assert tiny["L1"]["verdict"] == "pass"
    assert tiny["L3"]["verdict"] == "fail"

    p = dict(feet.parameters("full"), hip_range_deg=[-1.0, 1.0], knee_range_deg=[-1.0, 1.0])
    _, task = feet.dog_geometric(p)
    assert task["pass"] is False


@pytest.mark.parametrize("hip,knee", [
    ((10.0, 10.0), (-10.0, 40.0)),
    ((20.0, -10.0), (-10.0, 40.0)),
    ((-10.0, 30.0), (50.0, 10.0)),
    ((math.nan, 30.0), (-10.0, 40.0)),
    ((-10.0, math.inf), (-10.0, 40.0)),
])
def test_humanoid_rejects_malformed_ranges(hip, knee):
    with pytest.raises(ValueError):
        SagittalLeg().evaluate(hip, knee)


def test_dog_halved_grid_stays_above_proven_bound(monkeypatch):
    p = dict(feet.parameters("full"), hip_range_deg=list(feet.CANDIDATE))
    _, g = feet.dog_xml(p, "full")
    coarse = min((feet.sweep(g, p, side) for side in ("L", "R")), key=lambda r: r.gap)
    monkeypatch.setattr(feet, "STEP_DEG", 0.25)
    fine = min((feet.sweep(g, p, side) for side in ("L", "R")), key=lambda r: r.gap)
    assert fine.gap > coarse.lower_bound > 0.008
    assert fine.lower_bound > coarse.lower_bound


def test_robot_checks_reproduce_csv_and_provenance_offline():
    rows = list(rc.evaluate())
    assert rc.as_csv(rows) == (rc.DATA / "checks.csv").read_text(encoding="utf-8")

    # 3 reference baselines + 24 Claude 5.5 predictions
    assert len(rows) == 27
    preds = [r for r in rows if r["sample"] != "-"]
    assert len(preds) == 24

    tallies = {}
    for robot in ("android", "dog"):
        for cond in rc.CONDITIONS:
            sub = [r for r in preds if r["robot"] == robot and r["condition"] == cond]
            assert len(sub) == 6
            tallies[(robot, cond)] = sum(r["result"] == "pass" for r in sub)
    assert tallies == {
        ("android", "appearance"): 0,
        ("android", "brief"): 6,
        ("dog", "appearance"): 0,
        ("dog", "brief"): 2,
    }

    # Verify archived retry accounting in provenance.json matches all 30 API calls.
    prov = json.loads((rc.DATA / "provenance.json").read_text(encoding="utf-8"))
    assert prov["total_api_calls"] == 30
    assert prov["exhausted_calls"] == 6
    assert prov["scored_calls"] == 24
    dog_brief_scored = [c for c in prov["calls"]
                        if c["robot"] == "dog" and c["condition"] == "brief" and c["status"] == "scored"]
    dog_brief_exhausted = [c for c in prov["calls"]
                           if c["robot"] == "dog" and c["condition"] == "brief" and c["status"] == "exhausted_max_tokens"]
    assert len(dog_brief_scored) == 6 and all(c["max_tokens"] == 12000 for c in dog_brief_scored)
    assert len(dog_brief_exhausted) == 6 and all(c["max_tokens"] == 2000 and not c["parseable_json"] for c in dog_brief_exhausted)
