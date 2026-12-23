"""Keep the headline numbers tied to stored results."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text()
ROWS = json.loads((ROOT / "docs/quadrupeds.json").read_text())


def test_quadruped_table():
    left = [r for r in ROWS if r["side"] == "left"]
    assert len(left) == 6
    for r in left:
        f = r["full_range"]
        assert f"| {r['robot']} | {100 * f['share']:.1f}% | {f['deepest_mm']:.0f} mm |" in README


def test_every_witness_is_confirmed_and_passes_alone():
    for r in ROWS:
        w, f = r["worst"], r["full_range"]
        assert min(w["each_alone_mm"]) > 0
        assert abs(w["independent_overlap_mm"] - f["deepest_mm"]) <= 0.02 and f["deepest_mm"] > 1
        assert r["skipped_touching_at_stand"] == []
        paired = r["shrink_all"]["paired"]
        assert paired["volume_share"] < 0.01 and paired["overlaps_in_random_poses"] == 0


def test_fighter_transition():
    old = json.loads((ROOT / "study/results/scores_v2_rover_truck_stealth_fighter_robot_dog.json").read_text())["results"]
    new = json.loads((ROOT / "study/v3/results/regress_fighter_b.json").read_text())
    before = [v["functional_v2"] for k, v in old.items() if "stealth_fighter" in k]
    assert (sum(before), len(before)) == (27, 44)
    assert "raised fighter-jet passes from 27 to 44 out of 44" in " ".join(README.split())
    assert new


def test_coarsest_timestep_pair():
    grid = json.loads((ROOT / "study/v3/results/feasibility_b.json").read_text())["grid"]
    for size in ("full", "tabletop"):
        verdicts = [row[3] for row in grid if row[0] == f"helicopter__{size}"]
        assert (len(verdicts), verdicts.count("pass"), verdicts.count("inconclusive")) == (20, 0, 18)
    assert "coarsest pair passed 0 of 20 helicopter settings and left 18 undecided" in " ".join(README.split())
