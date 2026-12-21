"""Build a portable offline exhibit of the rover, dog and humanoid."""
import argparse
import base64
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURE = ROOT / 'docs/figures/rover_replay.svg'
STAGES = ('original', 'measured', 'springs', 'both')
LABELS = ('Predictions', '+ Travel limits', '+ Springs', '+ Dampers')
GROUPS = ('withheld', 'plain', 'informed')


def load_data():
    with (ROOT / 'docs/rover_swaps.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    data = {}
    for group in GROUPS:
        subset = [r for r in rows if r['label'].split('__')[3] == group]
        if len({r['label'] for r in subset}) != 14 or len(subset) != 14:
            raise ValueError(f'Expected 14 unique predictions for {group}')
        data[group] = {key: sum(r[key] == 'pass' for r in subset)
                       for key in (*STAGES, 'damping')}
    if len(rows) != 42:
        raise ValueError('Unexpected predictions in rover table')
    return data


def chart(counts):
    """A count chart, not individual answer IDs. The separate damping arm is in the text."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="266" viewBox="0 0 840 266" role="img">',
             '<title>Rover suspension · passes out of 14, cumulative substitutions</title>',
             '<rect width="840" height="266" rx="14" fill="#f2f6f6"/>',
             '<g fill="#122834" font-family="Arial, Helvetica, sans-serif" font-size="31" font-weight="bold">']
    for i, (stage, label) in enumerate(zip(STAGES, LABELS, strict=True)):
        y = 50 + 59 * i
        hits = counts[stage]
        parts.append(f'<text x="24" y="{y+11}">{label}</text>')
        for j in range(14):
            ink = '#08796e' if j < hits else '#d1dddf'
            parts.append(f'<rect x="{275+j*31}" y="{y-17}" width="25" height="34" rx="4" fill="{ink}"/>')
        parts.append(f'<text x="816" y="{y+11}" text-anchor="end">{hits}/14</text>')
    return '\n'.join([*parts, '</g>', '</svg>', ''])


CLIPS = {'rover': 'rover-comparison', 'dog': 'dog-clearance', 'android': 'humanoid-knee'}


def robot_data():
    with (ROOT / 'docs/robots/checks.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    keys = ('robot', 'condition', 'model', 'sample', 'reaches', 'single', 'pair', 'result')
    return [{k: row[k] for k in keys} for row in rows if row['sample'] != '-']


def render(data, start='rover'):
    if start not in CLIPS:
        raise ValueError("Unknown opening case")
    html = Path(__file__).with_name('viewer.html.in').read_text(encoding='utf-8')
    html = html.replace('__COUNTS__', json.dumps(data)).replace('__START__', start)
    html = html.replace('__CHECKS__', json.dumps(robot_data()).replace('<', r'\u003c'))
    for case, name in CLIPS.items():
        clip = base64.b64encode((ROOT / f'media/{name}.mp4').read_bytes()).decode()
        html = html.replace(f'__MOVIE_{case}__', clip)
    return html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chart', action='store_true', help='also regenerate the README figure')
    parser.add_argument('--start', choices=CLIPS, default='rover')
    parser.add_argument('--out', type=Path, default=ROOT / 'scratch/Derived-not-guessed.html')
    args = parser.parse_args()
    data = load_data()
    if args.chart:
        FIGURE.write_text(chart(data['withheld']), encoding='utf-8')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(data, args.start), encoding='utf-8')
    print(args.out)


if __name__ == '__main__':
    main()
