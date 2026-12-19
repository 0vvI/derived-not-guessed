"""Pre-registered secondary outcome: pass rate per test (pass = passes at dt and dt/2), per arm group.
Writes results/per_test.md.  usage: python per_test.py"""
import json
S = json.load(open("results/scores_v2_rover_truck_stealth_fighter_robot_dog.json"))["results"]
TESTS = {"rover_truck": ["R1_rest", "R2_drop", "R3_logs", "v2_R0_contact", "v2_R3_logs"],
         "stealth_fighter": ["F1_rest", "F2_drop", "F3_settle", "v2_F0_contact", "v2_F2_drop"],
         "robot_dog": ["D1_limits", "D2_function", "D3_stand"]}
GROUPS = [("derived", lambda k: k.startswith("derived")), ("plain", lambda k: "__plain__" in k),
          ("informed", lambda k: "__informed__" in k), ("withheld", lambda k: "__withheld__" in k)]
NOTE = ("Derived rows use the v2 derived rule (fighter damping ratio >= 1). Under the v1 rule the derived fighter "
        "failed F3 (0/2). Dog D2 is the 3/4 crouch as run (D-7).")
out = ["# Pass rate per test (both time steps)", "", NOTE, "", "| machine | test | " + " | ".join(g for g, _ in GROUPS) + " |",
       "|---|---|" + "---|" * len(GROUPS)]
for m, tests in TESTS.items():
    for t in tests:
        cells = []
        for g, sel in GROUPS:
            ks = [k for k in S if f"__{m}__" in f"__{k}" and sel(k)]
            ks = [k for k in ks if t in S[k]["dt"]]
            n = sum(bool(S[k]["dt"][t]["pass"]) and bool(S[k]["dt_half"][t]["pass"]) for k in ks)
            cells.append(f"{n}/{len(ks)}" if ks else "-")
        out.append(f"| {m} | {t} | " + " | ".join(cells) + " |")
open("results/per_test.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
