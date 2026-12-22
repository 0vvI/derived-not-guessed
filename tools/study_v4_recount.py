"""Recount the W2A, W2H, W2C and W3 follow-up studies from compact CSV exports.

Default: validate and summarize the shipped CSV tables in docs/.
With --source PATH_TO_STUDY_V4_RUNS --write: rebuild the three CSVs directly
from the study_v4 run folders (which live outside this repository).
With --source PATH_TO_STUDY_V4_RUNS --check: verify byte-for-byte parity.
"""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
HELI_CSV = DOCS / "helicopter_blind.csv"
ROVER_TRANSFER_CSV = DOCS / "rover_transfer.csv"
PILOT_CSV = DOCS / "pilot_families.csv"

HELI_FIELDS = (
    "label", "predictor", "size", "condition",
    "v4_verdict", "v3_verdict", "v4_F0", "v4_F1", "v4_F2", "v4_F3",
)
ROVER_FIELDS = (
    "arm", "family", "model", "size", "case",
    "v4_pass", "v2_four_tests_pass", "speed_pass", "payload_pass", "R3v2_pass",
)
PILOT_FIELDS = (
    "study", "family", "asset", "size", "arm", "case",
    "all_pass", "geom_pass", "dyn_pass", "apc_four_tests_pass",
)


def to_csv_text(rows, fields):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def extract_helicopter(runs_root):
    scores = json.loads((runs_root / "W2H_heli/scores.json").read_text(encoding="utf-8"))["results"]
    rows = []
    for label in sorted(scores):
        rec = scores[label]
        parts = label.split("__")
        predictor, size, cond = parts[0], parts[2], parts[3]
        if predictor == "derived":
            cond = "derived"
        v4 = rec["v4"]
        rows.append({
            "label": label,
            "predictor": predictor,
            "size": size,
            "condition": cond,
            "v4_verdict": v4["verdict"],
            "v3_verdict": rec["v3"]["verdict"],
            "v4_F0": v4["v2_F0_contact"],
            "v4_F1": v4["F1_rest"],
            "v4_F2": v4["v2_F2_drop"],
            "v4_F3": v4["F3_settle"],
        })
    return rows


def extract_rover_transfer(runs_root):
    path = runs_root / "W2A_rover/verdicts_v4.csv"
    rows = []
    with path.open(newline="", encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            rows.append({
                "arm": r["arm"],
                "family": r["family"],
                "model": r["model"],
                "size": r["size"],
                "case": r["case"],
                "v4_pass": int(r["case_v4"] == "PASS"),
                "v2_four_tests_pass": int(r["case_v2_four_tests"] == "PASS"),
                "speed_pass": int(r["speed_verdict"] == "PASS"),
                "payload_pass": int(r["payload_verdict"] == "PASS"),
                "R3v2_pass": int(r["R3v2_verdict"] == "PASS"),
            })
    rows.sort(key=lambda r: (r["family"], r["size"], r["arm"], r["case"]))
    return rows


def extract_pilot_families(runs_root):
    sources = (
        ("W2C", "wheeled", "ai_apc_ugv", runs_root / "W2C_eval/wheeled_v11/verdicts_merged.csv"),
        ("W2C", "arms", "ai_loader_crane", runs_root / "W2C_eval/arms/verdicts.csv"),
        ("W2C", "legs", "ai_biped_enforcer", runs_root / "W2C_eval/legs_v11/verdicts.csv"),
        ("W3", "legs", "alien_humanoid", runs_root / "W3/eval/alien_humanoid/verdicts.csv"),
        ("W3", "legs", "clockwork_guardian", runs_root / "W3/eval/clockwork_guardian/verdicts.csv"),
    )
    rows = []
    for study, family, asset, path in sources:
        grouped = defaultdict(list)
        with path.open(newline="", encoding="utf-8") as stream:
            for r in csv.DictReader(stream):
                if r["asset"] != asset:
                    raise ValueError(f"Asset mismatch in {path}: {r['asset']} != {asset}")
                arm = r["method"] if r["method"] in ("D", "B") else f"{r['predictor']}:{r['cond']}"
                grouped[(r["size"], arm, r["case"])].append(r)
        for (size, arm, case), tests in sorted(grouped.items()):
            all_ok = int(all(t["verdict"] in ("pass", "na") for t in tests))
            geom_tests = [t for t in tests if t["group"] == "geometric"]
            dyn_tests = [t for t in tests if t["group"] == "dynamic"]
            geom_ok = int(all(t["verdict"] in ("pass", "na") for t in geom_tests))
            dyn_ok = int(all(t["verdict"] in ("pass", "na") for t in dyn_tests))
            if asset == "ai_apc_ugv":
                four = [t for t in tests if t["test"] not in ("speed", "payload")]
                apc_four = str(int(all(t["verdict"] in ("pass", "na") for t in four)))
            else:
                apc_four = ""
            rows.append({
                "study": study,
                "family": family,
                "asset": asset,
                "size": size,
                "arm": arm,
                "case": case,
                "all_pass": all_ok,
                "geom_pass": geom_ok,
                "dyn_pass": dyn_ok,
                "apc_four_tests_pass": apc_four,
            })
    return rows


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def summarize_helicopter(rows):
    if len(rows) != 44 or len({r["label"] for r in rows}) != 44:
        raise ValueError(f"Expected 44 unique helicopter rows, got {len(rows)}")
    out = {}
    for rule in ("v4_verdict", "v3_verdict"):
        by_cond = defaultdict(Counter)
        for r in rows:
            by_cond[r["condition"]][r[rule]] += 1
        out[rule] = {k: dict(v) for k, v in sorted(by_cond.items())}
    return out


def summarize_rover_transfer(rows):
    if len(rows) != 720:
        raise ValueError(f"Expected 720 rover transfer rows, got {len(rows)}")
    by_fam = defaultdict(lambda: Counter())
    arch_by_arm = defaultdict(int)
    arch_arms = set()
    for r in rows:
        fam = r["family"]
        by_fam[fam]["n"] += 1
        by_fam[fam]["v4_pass"] += int(r["v4_pass"])
        by_fam[fam]["v2_four_tests_pass"] += int(r["v2_four_tests_pass"])
        by_fam[fam]["speed_pass"] += int(r["speed_pass"])
        if fam in ("withheld", "plain", "informed"):
            arch_arms.add(r["arm"])
            arch_by_arm[r["arm"]] += int(r["v4_pass"])
    archived = {
        "cases": sum(by_fam[f]["n"] for f in ("withheld", "plain", "informed")),
        "v4_pass": sum(by_fam[f]["v4_pass"] for f in ("withheld", "plain", "informed")),
        "v2_four_tests_pass": sum(by_fam[f]["v2_four_tests_pass"] for f in ("withheld", "plain", "informed")),
        "arms": len(arch_arms),
        "zero_pass_arms": sum(arch_by_arm[a] == 0 for a in arch_arms),
    }
    return {k: dict(v) for k, v in sorted(by_fam.items())}, archived


def summarize_pilot_families(rows):
    if len(rows) != 640:
        raise ValueError(f"Expected 640 W2C/W3 pilot rows, got {len(rows)}")
    cells = defaultdict(lambda: {"c1": None, "c2_c8_pass": 0, "c2_c8_total": 0,
                                 "apc4_c1": None, "apc4_c2_c8_pass": 0})
    seen = set()
    for r in rows:
        key = (r["study"], r["asset"], r["size"], r["arm"], r["case"])
        if key in seen:
            raise ValueError(f"Duplicate pilot row {key}")
        seen.add(key)
        slot = cells[(r["study"], r["asset"], r["size"], r["arm"])]
        ok = int(r["all_pass"])
        if r["case"].startswith("C1"):
            slot["c1"] = ok
            if r["apc_four_tests_pass"] != "":
                slot["apc4_c1"] = int(r["apc_four_tests_pass"])
        else:
            slot["c2_c8_total"] += 1
            slot["c2_c8_pass"] += ok
            if r["apc_four_tests_pass"] != "":
                slot["apc4_c2_c8_pass"] += int(r["apc_four_tests_pass"])
    if len(cells) != 80 or any(v["c1"] is None or v["c2_c8_total"] != 7 for v in cells.values()):
        raise ValueError("Incomplete W2C/W3 case grid")
    return dict(cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Path to study_v4/runs directory")
    parser.add_argument("--write", action="store_true", help="Write rebuilt CSVs into docs/")
    parser.add_argument("--check", action="store_true", help="Assert rebuilt CSVs match docs/ byte-for-byte")
    args = parser.parse_args()

    if args.source:
        heli_rows = extract_helicopter(args.source)
        rover_rows = extract_rover_transfer(args.source)
        pilot_rows = extract_pilot_families(args.source)
        bundles = (
            (HELI_CSV, HELI_FIELDS, heli_rows),
            (ROVER_TRANSFER_CSV, ROVER_FIELDS, rover_rows),
            (PILOT_CSV, PILOT_FIELDS, pilot_rows),
        )
        if args.write:
            for path, fields, rows in bundles:
                path.write_text(to_csv_text(rows, fields), encoding="utf-8")
                print(f"wrote {path.relative_to(ROOT)} ({len(rows)} rows)")
        if args.check:
            for path, fields, rows in bundles:
                rebuilt = to_csv_text(rows, fields)
                shipped = path.read_text(encoding="utf-8")
                if rebuilt != shipped:
                    raise SystemExit(f"Mismatch in {path.relative_to(ROOT)}")
                print(f"exact match: {path.relative_to(ROOT)} ({len(rows)} rows)")
    else:
        heli_rows = read_csv(HELI_CSV)
        rover_rows = read_csv(ROVER_TRANSFER_CSV)
        pilot_rows = read_csv(PILOT_CSV)

    heli = summarize_helicopter(heli_rows)
    print("W2H helicopter blind test (44 answers):")
    for rule, counts in heli.items():
        print(f"  {rule}: {counts}")

    fams, archived = summarize_rover_transfer(rover_rows)
    print("W2A rover 8-course transfer (720 arm-cases = 2,160 timestep runs):")
    for fam, c in fams.items():
        print(f"  {fam:9s}: v4={c['v4_pass']:3d}/{c['n']:3d}  v2_4test={c['v2_four_tests_pass']:3d}/{c['n']:3d}  speed={c['speed_pass']:3d}/{c['n']:3d}")
    print(f"  archived v0.1 predictions: {archived['v4_pass']}/{archived['cases']} v4 passes "
          f"({archived['zero_pass_arms']}/{archived['arms']} arms pass 0 cases), "
          f"{archived['v2_four_tests_pass']}/{archived['cases']} on v2 4-test subset")

    pilot = summarize_pilot_families(pilot_rows)
    print("W2C & W3 found-asset case passes (C1 + C2-C8 of 7):")
    for (study, asset, size) in sorted({(k[0], k[1], k[2]) for k in pilot}):
        parts = []
        for arm in ("D", "B", "gem:A", "gpt:A", "gem:G", "gpt:G", "gem:W", "gpt:W"):
            s = pilot[(study, asset, size, arm)]
            c1 = "P" if s["c1"] else "F"
            parts.append(f"{arm}={s['c2_c8_pass']}{c1}")
        print(f"  {study} {asset:18s} {size:8s}: " + "  ".join(parts))


if __name__ == "__main__":
    main()
