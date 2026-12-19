"""v3b existence gate (prereg_v3b.json): can any linear strut on a fixed grid pass the v3b tests with the shared
measured travel? Grid, per gear: static sag (spring zero to the pictured pose) c x stroke, c in {0.25, 0.5, 1, 2},
damping ratio in {0.5, 1, 2, 4, 8}; mass and loads by the shared mass rule. A machine x size is feasible if at least
one setting passes conclusively at dt and dt/2."""
import copy, itertools, json, math, sys
import concurrent.futures as cf
sys.path.insert(0, '.')
from air import GRAV, geometry, kinds
from air_b import run_both_b
from derive_air import derive

def params(key, c, z):
    m, s = key.split('__'); p = copy.deepcopy(derive(m, s)); g = geometry(m, s)
    stroke = {gg['kind']: gg['stroke'] for gg in g['gear']}
    for kind, n in p['_notes'].items():
        W = n['load_N']; k = W / (c * stroke[kind])
        p[kind] = {'spring_stiffness_N_per_m': k, 'springref_m': -c * stroke[kind],
                   'damping_N_s_per_m': 2 * z * math.sqrt(k * W / GRAV)}
    p.pop('_notes'); return p

def job(a):
    key, c, z = a
    m, s = key.split('__'); r = run_both_b(m, params(key, c, z), s)
    return key, c, z, r['tests']['verdict'], {t: r['tests'][t] for t in ('v2_F0_contact', 'F1_rest', 'v2_F2_drop', 'F3_settle')}, \
        round(r['dt']['v2_F2_drop']['metric'], 3), round(r['dt']['F3_settle']['settle_over_tau'], 2)

if __name__ == '__main__':
    keys = sys.argv[1:] or ['helicopter__full', 'helicopter__tabletop', 'heavy_bomber__full', 'heavy_bomber__tabletop']
    items = list(itertools.product(keys, [0.25, 0.5, 1, 2], [0.5, 1, 2, 4, 8]))
    out = []
    with cf.ProcessPoolExecutor(6) as ex:
        for r in ex.map(job, items):
            out.append(r); print(r, flush=True)
    feas = {k: sum(1 for r in out if r[0] == k and r[3] == 'pass') for k in keys}
    print('passing settings per cell:', feas)
    json.dump({'grid': out, 'passing': feas}, open('results/feasibility_b.json', 'w'), indent=1)
