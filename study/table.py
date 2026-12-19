import json, sys, collections
R = json.load(open(sys.argv[1]))
rows = collections.defaultdict(lambda: collections.Counter())
detail = {}
for lab, r in sorted(R["results"].items()):
    pred, machine, size, variant, s = lab.split("__")
    key = (machine, size, pred, variant)
    a = r.get("dt", {})
    for t, v in a.items():
        if isinstance(v, dict) and "pass" in v:
            rows[key][t] += int(bool(v["pass"]) and bool(r["dt_half"][t]["pass"]))
    rows[key]["n"] += 1
    rows[key]["functional"] += int(r.get("functional", False))
for key in sorted(rows):
    c = rows[key]; n = c.pop("n")
    print(" ".join(key).ljust(46), f"n={n}", " ".join(f"{t}:{c[t]}" for t in sorted(c)))
