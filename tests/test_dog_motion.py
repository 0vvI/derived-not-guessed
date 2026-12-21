import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import dog_motion as dm  # noqa: E402
import foot_clearance as fc  # noqa: E402

FRAMES = 7
GAPS_MM = {"archived": -80.63, "candidate": 14.12}


@pytest.fixture(scope="module")
def built():
    return dm.build("full", FRAMES)


@pytest.fixture(scope="module")
def geometry():
    return fc.dog_xml(fc.parameters("full"), "full")[1]


@pytest.mark.parametrize("variant", GAPS_MM)
def test_feet_match_analytic_positions_all_frames(built, geometry, variant):
    v = built[variant]
    track = v["track"]
    assert len(track) == FRAMES
    target = v["angles_deg"]
    for i, frame in enumerate(track):
        s = 0.0 if i == 0 else 1.0 if i == FRAMES - 1 else dm.smoothstep(i / (FRAMES - 1))
        angles = [s * a for a in target]
        assert frame["angles_deg"] == pytest.approx(angles, abs=1e-12)
        feet = []
        for name, hip, knee in zip(v["legs"], angles[::2], angles[1::2]):
            expected = fc.foot_positions(geometry["legs"][name], np.array([[hip, knee]]))[0]
            actual = frame["positions"][name][2]
            assert actual == pytest.approx(expected, abs=1e-9)
            feet.append(expected)
        gap = np.linalg.norm(feet[0] - feet[1]) - 2 * geometry["foot_r"]
        assert frame["gap_mm"] == pytest.approx(1000 * gap, abs=1e-6)


@pytest.mark.parametrize("variant,gap_mm", GAPS_MM.items())
def test_endpoint_gaps(built, variant, gap_mm):
    v = built[variant]
    assert v["gap_mm"] == pytest.approx(gap_mm, abs=0.005)
    assert v["track"][-1]["gap_mm"] == pytest.approx(gap_mm, abs=0.005)
    assert v["track"][-1]["angles_deg"] == v["angles_deg"]


@pytest.mark.parametrize("variant", GAPS_MM)
def test_resting_legs_unchanged(built, variant):
    v = built[variant]
    resting = [k for k in dm.LEGS if k not in v["legs"]]
    assert set(resting) == {"FR", "RR"}
    first = v["track"][0]["positions"]
    for frame in v["track"]:
        for k in resting:
            np.testing.assert_allclose(frame["positions"][k], first[k], atol=1e-12)


@pytest.mark.parametrize("frames", [1, 0, -3, 2.5, 7.0, "7", None, True])
def test_bad_frames_rejected(frames):
    with pytest.raises(ValueError):
        dm.build("full", frames)


def test_bad_size_rejected():
    with pytest.raises(ValueError):
        dm.build("huge", FRAMES)
