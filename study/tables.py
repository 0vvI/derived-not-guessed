"""Markdown tables for RESULTS.md from the score files (functional = every test passes at dt and dt/2)."""
import collections, json
V1 = json.load(open("results/scores_rover_truck_stealth_fighter_robot_dog.json"))["results"]
V2 = json.load(open("results/scores_v2_rover_truck_stealth_fighter_robot_dog.json"))["results"]
M = ["rover_truck", "stealth_fighter", "robot_dog"]
NAME = {"rover_truck": "rover", "stealth_fighter": "fighter", "robot_dog": "dog"}
ARM = {"derived": "derived", "gem": "Gemini (pictures)", "gpt": "GPT (text)", "opus": "Opus (pictures)"}

def cnt(R, key, flt):
    c = collections.Counter()
    for lab, r in R.items():
        pred, m, size, var, s = lab.split("__")
        if flt(pred, m, size, var):
            c[(m, size)] += 0
            c[("n", m, size)] += 1
            c[("ok", m, size)] += int(r[key])
    return c

def row(R, key, flt):
    c = cnt(R, key, flt)
    cells, tot, totn = [], 0, 0
    for m in M:
        for size in ("full", "tabletop"):
            n, ok = c[("n", m, size)], c[("ok", m, size)]
            cells.append(f"{ok}/{n}" if n else "–"); tot += ok; totn += n
    return cells + [f"{tot}/{totn} ({100 * tot / totn:.0f}%)" if totn else "–"]

hdr = "| arm | " + " | ".join(f"{NAME[m]} {s}" for m in M for s in ("full", "table")) + " | all |\n|---|" + "---|" * 7
out = []
out.append("### v1, frozen (prereg.json): functional share\n\n" + hdr)
for pred in ARM:
    for var in (["rule"] if pred == "derived" else ["plain", "informed"]):
        out.append(f"| {ARM[pred]}{'' if pred == 'derived' else ', ' + var} | " + " | ".join(row(V1, "functional", lambda p, m, s, v, pred=pred, var=var: p == pred and v == var)) + " |")
out.append("| all predictions | " + " | ".join(row(V1, "functional", lambda p, m, s, v: v in ("plain", "informed"))) + " |")
out.append("\n### v2 primary (prereg_v2.json + A2): derived against condition W (pictures or text, no measurements)\n\n" + hdr)
out.append("| derived (v2 rule) | " + " | ".join(row(V2, "functional_v2", lambda p, m, s, v: p == "derived")) + " |")
for pred in ("gem", "gpt", "opus"):
    out.append(f"| {ARM[pred]}, withheld | " + " | ".join(row(V2, "functional_v2", lambda p, m, s, v, pred=pred: p == pred and v == "withheld")) + " |")
out.append("| all withheld | " + " | ".join(row(V2, "functional_v2", lambda p, m, s, v: v == "withheld")) + " |")
out.append("\n### v2 tests on the v1 answers (exploratory: tests written after these scores were seen)\n\n" + hdr)
for var in ("plain", "informed"):
    for pred in ("gem", "gpt", "opus"):
        out.append(f"| {ARM[pred]}, {var} | " + " | ".join(row(V2, "functional_v2", lambda p, m, s, v, pred=pred, var=var: p == pred and v == var)) + " |")
    out.append(f"| all {var} | " + " | ".join(row(V2, "functional_v2", lambda p, m, s, v, var=var: v == var and p != "derived")) + " |")
# rise rule as written (A2) and R0/F0 sensitivity at +25%
rise = [lab for lab, r in V2.items() if "stealth_fighter" in lab and r["dt"]["v2_F2_drop"].get("as_written_rise_rule_pass")]
out.append(f"\nAs-written F2 rise rule (before A2): {len(rise)} of {sum('stealth_fighter' in l for l in V2)} fighter runs pass it ({', '.join(rise) or 'none'}).")
sens = collections.Counter()
for lab, r in V2.items():
    if "withheld" not in lab: continue
    a = r["dt"]
    if "v2_R0_contact" in a:
        ok = max(a["v2_R0_contact"]["bump_over_clearance"]) <= 1.25
        others = all(r["dt"][t]["pass"] and r["dt_half"][t]["pass"] for t in ("R1_rest", "R2_drop", "v2_R3_logs"))
    elif "v2_F0_contact" in a:
        ok = max(a["v2_F0_contact"]["bump_over_stroke"]) <= 1.25
        others = all(r["dt"][t]["pass"] and r["dt_half"][t]["pass"] for t in ("F1_rest", "v2_F2_drop", "F3_settle"))
    else:
        ok, others = True, r["functional_v2"]
    sens["n"] += 1; sens["ok"] += int(ok and others)
out.append(f"Sensitivity, R0 and F0 limits raised by 25%: {sens['ok']}/{sens['n']} withheld answers functional.")
open("results/tables.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
