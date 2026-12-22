"""Check the certificate on planar legs whose answer is known in closed form. Needs no downloads."""
import math

import mujoco
import numpy as np
import pytest

from tools.quadruped_audit import Pair, convex_overlap, points, wilson

LEG = """<body name="{n}t" pos="{x} 0 1"><joint name="{n}h" axis="0 1 0" range="-60 60"/>
<geom type="capsule" fromto="0 0 0 0 0 -.2" size=".01"/>
<body name="{n}s" pos="0 0 -.2"><joint name="{n}k" axis="0 1 0" range="-40 40"/>
<geom type="capsule" fromto="0 0 0 0 0 -.2" size=".01"/><geom type="sphere" pos="0 0 -.2" size=".02"/></body></body>"""


def legs(spacing):
    body = LEG.format(n="f", x=0) + LEG.format(n="r", x=spacing)
    return Pair(mujoco.MjModel.from_xml_string(f"<mujoco><worldbody>{body}</worldbody></mujoco>"),
                np.zeros(4), ("fh", "fk"), ("rh", "rk"))


def test_far_legs_are_certified_and_near_legs_are_not():
    assert legs(0.90).certify(legs(0.90).box(1.0))[0] == "verified"     # reach is 2 * 0.42
    pair = legs(0.30)
    verdict, pose, _ = pair.certify(pair.box(1.0))
    assert verdict == "counterexample"
    assert pair.clearance(pose) <= 0
    box = pair.box(1.0)
    assert np.all((box[:, 0] <= pose) & (pose <= box[:, 1]))


def test_movement_bound_holds_for_random_moves():
    pair, rng = legs(0.30), np.random.default_rng(1)
    for _ in range(300):
        q = rng.uniform(*pair.range.T)
        step = rng.uniform(-0.2, 0.2, 4)
        pair.pose(q)
        before = [pair.gap(a, b) for a, b in pair.cross]
        pair.pose(q + step)
        after = [pair.gap(a, b) for a, b in pair.cross]
        for (a, b), x, y in zip(pair.cross, before, after):
            assert abs(y - x) <= np.abs(step) @ (*pair.reach[a], *pair.reach[b]) + 1e-5


def test_certificate_is_tight_against_the_closed_form():
    # Hips only: two straight legs of length 0.4 meet when each foot swings in by asin((spacing - 0.04) / 0.8).
    pair = legs(0.30)
    pair.range[1] = pair.range[3] = (-1e-9, 1e-9)
    meet = math.asin(0.26 / 0.8)
    for angle, expected in ((meet - 0.01, "verified"), (meet + 0.01, "counterexample")):
        box = np.array([[-angle, angle], [-1e-9, 1e-9]] * 2)
        assert pair.certify(box)[0] == expected


def test_running_out_of_budget_is_not_a_pass():
    pair = legs(0.30)
    angle = math.asin(0.26 / 0.8) - 0.001
    assert pair.certify(np.array([[-angle, angle], [0, 0]] * 2), budget=5)[0] == "undecided"


def test_both_legs_count_in_the_bound():
    # Each foot can close most of the gap. One leg's movement alone would wrongly clear the cell.
    pair = legs(0.30)
    half = 0.4
    box = np.array([[-half, half], [0, 0]] * 2)
    a, b = pair.cross[-1]
    pair.pose(pair.stand)
    assert pair.gap(a, b) > pair.reach[a][0] * half      # passes with one leg
    assert pair.gap(a, b) < (pair.reach[a][0] + pair.reach[b][0]) * half
    assert pair.certify(box)[0] == "counterexample"


def test_independent_overlap_agrees_with_mujoco():
    pair, rng, seen = legs(0.30), np.random.default_rng(2), 0
    for _ in range(400):
        pair.pose(rng.uniform(*pair.range.T))
        for a, b in pair.cross:
            gap = pair.gap(a, b)
            if gap > -0.015:                               # the capsule cores do not cross
                assert convex_overlap(pair, a, b) == pytest.approx(-gap, abs=1e-5)
                seen += gap < 0
    assert seen > 5


@pytest.mark.parametrize("shape", ['type="box" size=".1 .2 .3"', 'type="cylinder" size=".1 .3"'])
def test_points_bound_flat_shapes(shape):
    xml = f'<mujoco><worldbody><geom {shape}/><geom type="sphere" size=".05" pos="0 0 .34"/></worldbody></mujoco>'
    model = mujoco.MjModel.from_xml_string(xml)
    p, r = points(model, 0)
    assert r == 0 and p[:, 2].max() == pytest.approx(0.3) and np.linalg.norm(p[:, :2], axis=1).min() >= 0.1
    data = mujoco.MjData(model)
    mujoco.mj_kinematics(model, data)
    fake = type("P", (), dict(model=model, data=data))
    assert convex_overlap(fake, 0, 1) == pytest.approx(0.01, abs=1e-6)
    model.geom_pos[1, 2] = 0.27                         # centre now inside: 30 mm to the top face plus the radius
    mujoco.mj_kinematics(model, data)
    assert convex_overlap(fake, 0, 1) == pytest.approx(0.08, abs=1e-6)


def test_our_dog_fails_before_the_repair_and_verifies_after():
    from tools.foot_clearance import CANDIDATE, dog_xml, parameters
    p = parameters("full")
    model = mujoco.MjModel.from_xml_string(dog_xml(p, "full")[0])
    for side in "LR":
        pair = Pair(model, np.zeros(model.nq), ("F" + side + "_hip", "F" + side + "_knee"),
                    ("R" + side + "_hip", "R" + side + "_knee"))
        feet = [(model.geom("F" + side + "_foot").id, model.geom("R" + side + "_foot").id)]
        for hips, margin, expected in ((p["hip_range_deg"], 0, "counterexample"), (CANDIDATE, 0.013, "verified")):
            box = np.radians([hips, p["knee_range_deg"]] * 2)
            assert pair.certify(box, feet, margin)[0] == expected


def test_shapes_with_contact_disabled_still_move():
    pair = legs(0.30)
    a, b = pair.cross[-1]
    pair.model.geom_contype[[a, b]] = pair.model.geom_conaffinity[[a, b]] = 0
    pair = Pair(pair.model, np.zeros(4), ("fh", "fk"), ("rh", "rk"))
    assert pair.certify(pair.box(1.0), [(a, b)])[0] == "counterexample"


def test_reported_endpoint_is_the_one_that_was_verified():
    pair, passed = legs(0.30), []

    def oracle(s, *_):
        if s in (0.1, 0.2, 0.3, 0.4):
            return "undecided", None, 1
        if s <= 0.023438:
            passed.append(s)
            return "verified", None, 1
        return "counterexample", None, 1

    pair.verify_scale = oracle
    assert pair.largest_scale(True)[0] in passed


def test_zero_is_a_verified_endpoint():
    low, high = legs(0.30).largest_scale(True, hips_only=True)      # knees alone leave 2.9 mm
    assert low == 0.0 and 0 < high <= 0.01


def test_integer_pose_budget_and_nan():
    pair = Pair(legs(0.25).model, [0, 0, 0, 0], ("fh", "fk"), ("rh", "rk"))
    assert pair.stand.dtype == float
    pair = legs(0.91)
    box = np.array([[-math.pi / 3, math.pi / 3], [0, 0]] * 2)
    assert pair.certify(box, budget=2) == ("undecided", None, 1)
    assert pair.certify(box, budget=3)[0] == "verified"
    with pytest.raises(ValueError):
        pair.certify(box, margin=math.nan)


def test_low_precision_box_is_not_wrongly_verified():
    t = 0.50048828125
    box = np.array([[-t, -.5], [0, 0], [.5, t], [0, 0]], dtype=np.float16)
    assert legs(0.42386).certify(box)[0] == "counterexample"


def test_wilson():
    assert wilson(0, 20)[0] == 0.0
    assert wilson(5, 10) == pytest.approx([0.2366, 0.7634], abs=1e-4)
