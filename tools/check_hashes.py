#!/usr/bin/env python3
"""Re-hash every shipped frozen file listed in the FROZEN*.sha256 lists and predict/cells.sha256.

Prints one line per list entry: ok, MISMATCH, withheld (not shipped), or changed after freeze (see DEVIATIONS).
Check the lists against the recorded manifest and allow only documented revisions.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(ROOT, "study")
LISTS = [
    ("FROZEN.sha256", ""),
    ("FROZEN_v2.sha256", ""),
    ("FROZEN_v3.sha256", ""),
    ("FROZEN_v3b.sha256", ""),
    ("FROZEN_v3b_score.sha256", "v3"),
    ("v3/FROZEN_v3.sha256.copy", ""),
    ("results/FROZEN_v2_A2.sha256", ""),
    ("predict/cells.sha256", ""),
]
KNOWN = {
    ("FROZEN.sha256", "proxy_geom.py"): "R0 clearance field (RESULTS.md, Checks)",
    ("FROZEN.sha256", "measure/geom.json"): "D-5, D-6",
    ("FROZEN_v2.sha256", "score.py"): "D-12",
    ("results/FROZEN_v2_A2.sha256", "score.py"): "D-12",
    ("FROZEN_v3.sha256", "v3/measure/geom_v3.json"): "V3-D1, V3-N1",
    ("v3/FROZEN_v3.sha256.copy", "v3/measure/geom_v3.json"): "V3-D1, V3-N1",
}
# Post-freeze revisions shipped in the archived release. A known deviation
# must not allow arbitrary future edits to that file.
REVISED = {
    "proxy_geom.py": "eb3b9d7e9fe8810a3f7552a7ffba2595c9f80dcf3b66c5fe3f5d9c2e8cda56c0",
    "measure/geom.json": "930fc9734426d27c2cef3d14fca06f4bc664fbdb25a9ae90256f4f3bcfbf0799",
    "score.py": "b566ab233193fd0bcc21b81ae82180ab84db88505f5a662a03b0364943fad3ca",
    "v3/measure/geom_v3.json": "2a29deeba1b76fe0362d7a4a28ced85c3bdd83778413385d4998a0f136dffbf6",
}
HASH_LINE = re.compile(r"^([0-9a-f]{64})\s+(\S.*)$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    counts = {"ok": 0, "MISMATCH": 0, "withheld": 0, "changed": 0, "skipped": 0}
    failures = []
    with open(os.path.join(ROOT, "docs", "PREREGISTRATION.md"), encoding="utf-8") as f:
        manifest = dict(re.findall(r"^\| `([^`]+)` \| [^|]+ \| `([a-f0-9]{64})` \| [0-9]+ \|$", f.read(), re.M))
    for lst, base in LISTS:
        list_path = os.path.join(STUDY, lst)
        if not os.path.isfile(list_path) or sha256(list_path) != manifest.get(lst):
            counts["MISMATCH"] += 1
            failures.append(lst)
            print(f"MISMATCH (list vs PREREGISTRATION.md)   {lst}")
            continue
        with open(list_path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line.strip():
                    continue
                m = HASH_LINE.match(line)
                if not m:
                    counts["skipped"] += 1
                    print(f"note  {lst}: non-hash line skipped: {line}")
                    continue
                want, rel = m.group(1), os.path.normpath(os.path.join(base, m.group(2)))
                path = os.path.join(STUDY, rel)
                if not os.path.exists(path):
                    if "/pics/" in rel or rel.startswith("pics/"):
                        counts["withheld"] += 1
                        print(f"withheld (not shipped)                 {lst}  {rel}")
                    else:
                        counts["MISMATCH"] += 1
                        failures.append(rel)
                        print(f"MISMATCH (missing)                     {lst}  {rel}")
                    continue
                got = sha256(path)
                if got == want:
                    counts["ok"] += 1
                    print(f"ok                                     {lst}  {rel}")
                elif (lst, rel) in KNOWN and got == REVISED[rel]:
                    counts["changed"] += 1
                    print(f"changed after freeze (see DEVIATIONS: {KNOWN[(lst, rel)]})  {lst}  {rel}")
                else:
                    counts["MISMATCH"] += 1
                    failures.append(rel)
                    print(f"MISMATCH                               {lst}  {rel}")
    print("summary: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
