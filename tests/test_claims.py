import json
import math
import os

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(ROOT, "study")


def load(path):
    with open(os.path.join(STUDY, path)) as f:
        return json.load(f)


CLAIMS = json.load(open(os.path.join(ROOT, "docs", "claims.json")))


@pytest.mark.parametrize("claim", CLAIMS, ids=[c["id"] for c in CLAIMS])
def test_claim(claim):
    got = eval(claim["expr"], {"json": json, "np": np, "load": load, "math": math})
    assert got == claim["expected"], (claim["id"], got)
