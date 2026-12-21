"""Keep the opening chart, embedded evidence and all three clips tied to the archive."""
import base64
import csv
import json
import re
import xml.etree.ElementTree as ET

import pytest

from tools import make_viewer as viewer
from tools.rover_swaps import SCORES


def test_figure_and_viewer_use_the_saved_counts_and_all_clips():
    data = viewer.load_data()
    figure = viewer.FIGURE.read_text(encoding='utf-8')
    assert figure == viewer.chart(data['withheld'])
    labels = [node.text for node in ET.fromstring(figure).findall('.//{*}text')]
    assert labels[1::2] == ['3/14', '6/14', '11/14', '14/14']

    page = viewer.render(data, start='rover')
    # Deterministic output with no leftover placeholders and no external network references.
    assert page == viewer.render(data, start='rover')
    assert not re.search(r'__[A-Z_a-z]+__', page)
    assert 'http://' not in page and 'https://' not in page
    assert 'fetch(' not in page and '@import' not in page

    assert 'const counts = ' + json.dumps(data) in page
    checks = viewer.robot_data()
    assert len(checks) == 24
    assert 'const checks = ' + json.dumps(checks) in page

    for case, stem in viewer.CLIPS.items():
        m = re.search(rf'{case}:"data:video/mp4;base64,([^"]+)"', page)
        assert m is not None, f'missing embedded clip for {case}'
        assert base64.b64decode(m.group(1), validate=True) == (viewer.ROOT / f'media/{stem}.mp4').read_bytes()

    for case in viewer.CLIPS:
        assert f"changeCase('{case}');" in viewer.render(data, start=case)

    with pytest.raises(ValueError):
        viewer.render(data, start='unknown')


def test_hero_peaks_and_verdicts_at_both_timesteps():
    archive = json.loads(SCORES.read_text())['results']
    with (viewer.ROOT / 'docs/rover_clip.csv').open(newline='') as f:
        trace = list(csv.DictReader(f))
    assert [int(r['source_frame']) for r in trace] == list(range(231, 399))
    for name, series, peak, passed in (
        ('derived__rover_truck__full__rule__s1', 'derived_pct', 92, True),
        ('gpt__rover_truck__full__withheld__s3', 'gpt_pct', 104, False),
    ):
        for step in ('dt', 'dt_half'):
            run = archive[name][step]
            assert run['v2_R3_logs']['pass'] is passed
            assert round(100 * run['R3_logs']['max_q_over_bump']) == peak
        sampled = max(float(r[series]) for r in trace)
        actual = archive[name]['dt']['R3_logs']['max_q_over_bump'] * 100
        assert 0 <= actual - sampled < 0.3
