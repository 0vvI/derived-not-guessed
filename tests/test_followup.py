import math
import os
from statistics import mean

import mujoco
import numpy as np
import pytest

from tools import check_hashes, foot_clearance as feet, paired, refine, rescore


@pytest.mark.parametrize("size,scale", [("full", 1.0), ("tabletop", 1/3)])
def test_foot_witness_and_bound(size, scale, tmp_path):
    p = feet.parameters(size)
    old, pose, xml = feet.analyse(size, p)
    assert all(t["pass"] for t in feet.dog_geometric(p))
    assert old.gap == pytest.approx(-0.080631 * scale, abs=1e-6)
    # Re-open the exported MJCF and require an actual MuJoCo contact.
    path = tmp_path / "dog.xml"
    feet.export_pose(path, xml, pose)
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, model.key("closest_sample").id)
    mujoco.mj_forward(model, data)
    target = {model.geom(k + "_foot").id for k in old.legs}
    assert any(set(c.geom) == target and math.isclose(c.dist, old.gap, abs_tol=1e-9)
               for c in data.contact)
    candidate = dict(p, hip_range_deg=feet.CANDIDATE)
    assert all(t["pass"] for t in feet.dog_geometric(candidate))
    new, _, _ = feet.analyse(size, candidate)
    assert new.gap == pytest.approx(0.01411946 * scale, abs=1e-6)
    assert 0.008 * scale < new.lower_bound < new.gap


def test_fk_matches_mujoco_away_from_extrema():
    xml, g = feet.dog_xml(feet.parameters("full"), "full")
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    for name, leg in g["legs"].items():
        angles = np.array([[0, 0], [-12.31, 17.4], [23.5, 50.18], [7.5, -8.1]])
        for (h, k), xyz in zip(angles, feet.foot_positions(leg, angles)):
            data.joint(name + "_hip").qpos[0] = math.radians(h)
            data.joint(name + "_knee").qpos[0] = math.radians(k)
            mujoco.mj_forward(model, data)
            np.testing.assert_allclose(data.geom(name + "_foot").xpos, xyz, atol=1e-10, rtol=0)


def test_recount_and_influence():
    rows = paired.read_table()
    paired.validate(rows)
    n, losses, gaps = paired.summary(rows, "W7", 9, 12)
    assert (n, losses["D3"], losses["E"]) == (70, 2, 6)
    assert sorted(gaps.values()) == [0] * 7 + [0.125, 0.5]
    assert mean(v for a, v in gaps.items() if a != "zs_skeleton_deckhand") == 0.015625
    n, losses, gaps = paired.summary(rows, "W7", 2, 8)
    assert (n, losses["D3"], losses["E"]) == (126, 8, 0)
    n, losses, gaps = paired.summary(rows, "W9", 2, 12)
    assert n == 22 and not any(losses.values()) and len(gaps) == 1
    with pytest.raises(ValueError):
        paired.validate(rows[:-1])
    with pytest.raises(ValueError):
        paired.validate(rows + rows[:1])


def test_rescore_starts_without_answers_and_rejects_drift(tmp_path, monkeypatch):
    dst = tmp_path / "study"
    rescore.copy_study(dst)
    assert all(not (dst / rel).exists() for _, rel in rescore.ROUNDS)
    monkeypatch.setattr(check_hashes, "STUDY", str(dst))
    assert check_hashes.main() == 0
    # This file had an accepted revision and no later freeze would catch edits.
    geom = dst / "measure/geom.json"
    original = geom.read_bytes()
    geom.write_bytes(original + b" ")
    assert check_hashes.main() == 1
    geom.write_bytes(original)
    (dst / "FROZEN.sha256").write_text("")
    assert check_hashes.main() == 1


def test_refinement_roster():
    cases = list(refine.cases(True))
    assert len(cases) == len({row[0] for row in cases}) == 86
    assert sum(row[3] == "grid" for row in cases) == 40


@pytest.mark.skipif(os.environ.get("RUN_SLOW") != "1", reason="slow: set RUN_SLOW=1")
def test_helicopter_refinement():
    _, _, peaks, tests = refine.refine(next(refine.cases(False)))
    assert [j["verdict"] for j in tests] == ["inconclusive", "pass", "pass"]
    assert all(p < 0.98 for p in peaks)
    assert peaks[0] - peaks[1] > 0.0196 > peaks[1] - peaks[2] > peaks[2] - peaks[3] > 0


def test_paired_mesh_recount():
    import csv
    import json
    from collections import Counter

    with (paired.TABLE.parent / "dog_pairs.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    results = json.loads((feet.STUDY / rescore.ROUNDS[0][1]).read_text())["results"]
    assert len(rows) == 44
    assert {r["label"] for r in rows} == {k for k in results if "__robot_dog__" in k}
    for row in rows:
        expected = results[row["label"]]["dt"]["D1_limits"]["pass"]
        assert row["single_pass"] == str(int(expected))
        assert row["pair_pass"] in ("0", "1")
    assert Counter(r["label"].split("__")[3] for r in rows
                   if r["single_pass"] == r["pair_pass"] == "1") == {"informed": 11}
