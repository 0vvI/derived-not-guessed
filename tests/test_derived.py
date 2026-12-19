import json
import math
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(ROOT, "study")
sys.path.insert(0, STUDY)
import derive  # noqa: E402

V2 = json.load(open(os.path.join(STUDY, "results", "derived_all_v2.json")))
REL = 1e-9


def close(a, b):
    return abs(a - b) <= REL * max(abs(a), abs(b), 1e-300)


def fighter_v2(size):
    """The v2 fighter rule as written in derived_all_v2.json: zeta = max(stroke zeta, 1.0)."""
    out = derive.fighter(size)
    for name in ("nose", "main"):
        a, n = out[name], out["_notes"][name]
        zeta2 = max(n["zeta"], 1.0)
        a["damping_N_s_per_m"] = 2 * zeta2 * math.sqrt(a["spring_stiffness_N_per_m"] * n["load_N"] / derive.GRAV)
        n["zeta_v2"] = zeta2
    return out


@pytest.mark.parametrize("size", ["full", "tabletop"])
def test_rover_matches_v2_file(size):
    mine = derive.rover(size)
    ref = V2[f"rover_truck__{size}"]
    assert close(mine["total_mass_kg"], ref["total_mass_kg"])
    assert close(mine["wheel_mass_kg"], ref["wheel_mass_kg"])
    for ax in ("front", "middle", "rear"):
        for key in ("spring_stiffness_N_per_m", "damping_N_s_per_m", "springref_m"):
            assert close(mine["axles"][ax][key], ref["axles"][ax][key]), (ax, key)


@pytest.mark.parametrize("size", ["full", "tabletop"])
def test_fighter_matches_v2_file_under_v2_rule(size):
    mine = fighter_v2(size)
    ref = V2[f"stealth_fighter__{size}"]
    assert close(mine["total_mass_kg"], ref["total_mass_kg"])
    for g in ("nose", "main"):
        assert close(mine["gear_unsprung_mass_kg"][g], ref["gear_unsprung_mass_kg"][g])
        for key in ("spring_stiffness_N_per_m", "damping_N_s_per_m", "springref_m"):
            assert close(mine[g][key], ref[g][key]), (g, key)
        assert mine["_notes"][g]["zeta_v2"] == ref["_notes"][g]["zeta_v2"]
