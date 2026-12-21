"""Rescore saved, full-size Claude answers on joint geometry only. No network."""
import argparse
import csv
import io
import json
from pathlib import Path

if __package__:
    from . import foot_clearance as feet
    from .humanoid import SagittalLeg
else:
    import foot_clearance as feet
    from humanoid import SagittalLeg

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'docs/robots'
MODELS = ('claude-sonnet-5-5', 'claude-opus-5-5')
CONDITIONS = ('appearance', 'brief')


def inputs():
    rows = json.loads((DATA / 'predictions.json').read_text(encoding='utf-8'))
    keys = {(r['robot'], r['prompt'], r['model'], r['sample']) for r in rows}
    expected = {(machine, f'{machine}_{c}.txt', m, i)
                for machine in ('android', 'dog') for c in CONDITIONS
                for m in MODELS for i in (1, 2, 3)}
    if keys != expected or len(keys) != len(rows):
        raise ValueError("Missing, unexpected or repeated prediction IDs")
    return rows


def limits():
    leg = SagittalLeg()
    hip, knee = leg.derive()
    yield 'android', 'derived', '-', '-', hip, knee
    p = feet.parameters('full')
    yield 'dog', 'archived', '-', '-', p['hip_range_deg'], p['knee_range_deg']
    yield 'dog', 'paired', '-', '-', feet.CANDIDATE, p['knee_range_deg']
    for row in inputs():
        condition = Path(row['prompt']).stem.split('_')[-1]
        answer = row['answer']
        yield (row['robot'], condition, row['model'], row['sample'],
               answer['hip_range_deg'], answer['knee_range_deg'])


def evaluate():
    for robot, condition, model, sample, hip, knee in limits():
        row = dict(robot=robot, condition=condition, model=model, sample=sample,
                   hip_min=hip[0], hip_max=hip[1], knee_min=knee[0], knee_max=knee[1])
        if robot == 'android':
            result = SagittalLeg().evaluate(hip, knee)
            row.update(single=result['L1']['verdict'], reaches=result['L3']['verdict'],
                       pair='na', foot_gap_mm='', peak_overlap_mm=round(result['peak_mm'], 4))
        else:
            # Only angles vary. The archived masses do not affect this kinematic check.
            p = dict(feet.parameters('full'), hip_range_deg=hip, knee_range_deg=knee)
            grid, task = feet.dog_geometric(p)
            r, _, _ = feet.analyse('full', p)
            pair = 'fail' if r.gap < 0 else 'pass' if r.lower_bound > 0 else 'uncertain'
            grid_status = 'outside' if grid['outside_swept_grid'] else (
                'pass' if grid['pass'] else 'fail')
            row.update(single=grid_status, reaches='pass' if task['pass'] else 'fail',
                       pair=pair, foot_gap_mm=round(1000 * r.gap, 4), peak_overlap_mm='')
        checks = [row[k] for k in ('single', 'reaches', 'pair')]
        row['result'] = ('fail' if 'fail' in checks else 'uncertain'
                         if {'outside', 'uncertain'}.intersection(checks) else 'pass')
        yield row


def as_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', action='store_true', help='print regenerated table')
    args = parser.parse_args()
    rows = list(evaluate())
    saved = as_csv(rows)
    if args.csv:
        print(saved, end='')
        return
    if saved != (DATA / 'checks.csv').read_text(encoding='utf-8'):
        raise SystemExit('Recomputed results differ from checks.csv')
    for robot in ('dog', 'android'):
        for condition in ('archived', 'paired', 'derived', *CONDITIONS):
            group = [row for row in rows if row['robot'] == robot and row['condition'] == condition]
            if group:
                count = sum(row['result'] == 'pass' for row in group)
                uncertain = sum(row['result'] == 'uncertain' for row in group)
                print(f'{robot:8} {condition:12} {count}/{len(group)} pass, {uncertain} uncertain')


if __name__ == '__main__':
    main()
