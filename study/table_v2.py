import json, sys, collections
R = json.load(open(sys.argv[1]))["results"]
V2 = {"rover_truck": ["v2_R0_contact", "R1_rest", "R2_drop", "v2_R3_logs"],
      "stealth_fighter": ["v2_F0_contact", "F1_rest", "v2_F2_drop", "F3_settle"],
      "robot_dog": ["D1_limits", "D2_function", "D3_stand"]}
rows = collections.defaultdict(collections.Counter)
for lab, r in R.items():
    pred, machine, size, variant, s = lab.split("__")
    key = (machine, size, variant, pred)
    rows[key]["n"] += 1
    rows[key]["functional_v2"] += int(r["functional_v2"])
    for t in V2[machine]:
        rows[key][t] += int(r["dt"][t]["pass"] and r["dt_half"][t]["pass"])
order = {"derived": 0, "gem": 1, "gpt": 2, "opus": 3}
vorder = {"rule": 0, "withheld": 1, "plain": 2, "informed": 3}
for key in sorted(rows, key=lambda k: (k[0], k[1], vorder[k[2]], order[k[3]])):
    c = rows[key]; n = c["n"]
    print(" ".join(key).ljust(40), f"functional {c['functional_v2']}/{n}  ", "  ".join(f"{t.replace('v2_','')}:{c[t]}" for t in V2[key[0]]))
