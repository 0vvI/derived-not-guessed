import copy

import pytest

from tools import joint_results as joint
from tools import rover_swaps as rover


def test_joint_studies_keep_the_design_denominator():
    rows = joint.read_table()
    assert len(rows) == 14 * (5 + 6 + 3)
    n, counts, gaps = joint.summarize(rows, "W4")
    assert n == 64
    assert counts == dict(D1=0, D2=63, K10=59, gem_W=0, gpt_W=0, gem_A=42, gpt_A=40)
    assert gaps["D2 minus A"] == pytest.approx(.3412, abs=.0001)
    for study, eligible, brief, rules in (("W5", 78, 48, 74), ("W6", 40, 28, 38)):
        n, counts, gaps = joint.summarize(rows, study)
        assert n == counts["D2"] == counts["gpt_E"] == eligible
        assert (counts["gpt_A"], counts["gpt_R"]) == (brief, rules)
        assert gaps["D2 minus gpt_E"] == 0
    with pytest.raises(ValueError):
        joint.summarize(rows[1:], "W4")


def test_mass_matched_suspension():
    for size, p, _ in rover.inputs().values():
        original = copy.deepcopy(p)
        q = rover.variants(p, size)
        assert p == original == q["original"]
        assert all(r["total_mass_kg"] == p["total_mass_kg"] and
                   r["wheel_mass_kg"] == p["wheel_mass_kg"] for r in q.values())
        load = 0
        for name in p["axles"]:
            base, springs, damping, both = (
                q[arm]["axles"][name] for arm in rover.ARMS[1:])
            assert "bump_m" not in base and "droop_m" not in base
            assert springs["damping_N_s_per_m"] == base["damping_N_s_per_m"]
            assert damping["damping_N_s_per_m"] == both["damping_N_s_per_m"]
            for field in ("spring_stiffness_N_per_m", "springref_m"):
                assert damping[field] == base[field]
                assert springs[field] == both[field]
            load += -2 * both["spring_stiffness_N_per_m"] * both["springref_m"]
        assert load == pytest.approx(rover.sprung(p) * rover.derive.GRAV)


def test_rover_replay_counts_and_regressions():
    rows = rover.read_table()
    rover.validate(rows, rover.inputs())
    for condition, expected in [
        ("withheld", [3, 6, 11, 5, 14]),
        ("plain", [9, 9, 13, 4, 14]),
        ("informed", [14, 14, 14, 13, 14]),
    ]:
        group = [row for label, row in rows.items() if label.split("__")[3] == condition]
        assert [sum(row[arm] == "pass" for row in group) for arm in rover.ARMS] == expected
    assert sum(r["measured"] == "pass" and r["damping"] != "pass" for r in rows.values()) == 8
    assert all(r["original"] != "pass" or r["springs"] == "pass" for r in rows.values())
