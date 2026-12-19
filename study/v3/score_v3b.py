"""v3b scoring: score_v3.py with the v3b drop test (air_b.run_both_b). Writes results/scores_v3b.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_v3
from air_b import run_both_b
score_v3.run_both = run_both_b
_dump = json.dump
def dump(obj, f, **kw):
    if getattr(f, 'name', '').endswith('scores_v3.json'):
        f.close(); f = open(os.path.join(HERE, 'results', 'scores_v3b.json'), 'w')
    return _dump(obj, f, **kw)
score_v3.json.dump = dump
if __name__ == '__main__':
    score_v3.main()
