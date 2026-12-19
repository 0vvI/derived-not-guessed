"""Existence check, no answers involved: can any linear spring-damper with the measured travel pass the frozen F tests?
Scales the derived stiffness (springref kept so the static load sits at q = 0 where possible) and the damping ratio."""
import json, sys, math, copy, itertools
import concurrent.futures as cf
sys.path.insert(0, '.')
from air import run, GRAV
D = json.load(open('results/derived_v3.json'))

def job(a):
    key, ks, z = a
    m, s = key.split('__'); p = copy.deepcopy(D[key])
    for kind, n in p['_notes'].items():
        g = p[kind]; k0 = g['spring_stiffness_N_per_m']; W = n['load_N']
        k = k0 * ks; g['spring_stiffness_N_per_m'] = k
        g['springref_m'] = -W / k            # static position stays at q = 0
        mg = W / GRAV; g['damping_N_s_per_m'] = 2 * z * math.sqrt(k * mg)
    r = run(m, p, s, 1.0)
    return key, ks, z, {t: r[t]['pass'] for t in ('v2_F0_contact', 'F1_rest', 'v2_F2_drop', 'F3_settle')}, round(r['v2_F2_drop']['metric'], 3), round(r['F3_settle']['settle_over_tau'], 2)

if __name__ == '__main__':
    items = list(itertools.product(['helicopter__full', 'heavy_bomber__full'], [0.5, 1, 2, 4], [0.5, 1, 2, 4, 8]))
    out = []
    with cf.ProcessPoolExecutor(6) as ex:
        for r in ex.map(job, items):
            out.append(r); print(r, flush=True)
    json.dump(out, open('results/feasibility_grid.json', 'w'), indent=1)
