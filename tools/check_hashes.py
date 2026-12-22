#!/usr/bin/env python3
"""Re-hash every shipped frozen file listed in the FROZEN*.sha256 lists and predict/cells.sha256.

Prints one line per list entry: ok, MISMATCH, withheld (not shipped), changed after freeze
(see DEVIATIONS), or local folder path removed before publication.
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
# The local folder prefix was removed from these prompts before publication. Nothing else in them changed.
CLEANED = {
    "predict/cells/robot_dog__full__informed__pictures.md": "771dcfd6f7155c3b91e8530b480292933c8fad0f9db7944763ccd12c68c448ae",
    "predict/cells/robot_dog__full__plain__pictures.md": "cbb954835d6f4462ecf485b724a1b3063a0f3a1f236fa6a1f9653589fc1fcd5c",
    "predict/cells/robot_dog__tabletop__informed__pictures.md": "1ec112d14195f41507803c0d433265d2729cb9d939954cb0bd6124dc09119eb3",
    "predict/cells/robot_dog__tabletop__plain__pictures.md": "4b265780157a83bb37f952c2526f47d6f1941e6a101b63dd28c8c9385f2c2e41",
    "predict/cells/rover_truck__full__informed__pictures.md": "f2276014035e6c1378e3a27cb6d5989111d5cf9cd43f23bd3781015e29638063",
    "predict/cells/rover_truck__full__plain__pictures.md": "2502cf4de28b25a75bffc9ef8a7480878ca60b5e0902f1860d5b77663d0b212d",
    "predict/cells/rover_truck__tabletop__informed__pictures.md": "317d4b60ae814289f48fe7bb36ff9adda7c26f55f3581a6fe461e1a7f8c4bdb4",
    "predict/cells/rover_truck__tabletop__plain__pictures.md": "e024e7de7f7214abce5e997f78542c4bac77cb9803f37210c4533e16de8cb306",
    "predict/cells/stealth_fighter__full__informed__pictures.md": "d7f778cd25497f7c8396e3d62b6fa694af2953f71af4e56ac6189cd71a0ce5be",
    "predict/cells/stealth_fighter__full__plain__pictures.md": "fb480700f299392d59d681bf9711987b10789e33e8d1240aeea53b16345637aa",
    "predict/cells/stealth_fighter__tabletop__informed__pictures.md": "95dcc35d25afe66f80d1cecf611bf6b8033895397f8b20d915c80301a494ffbf",
    "predict/cells/stealth_fighter__tabletop__plain__pictures.md": "d40acaaa2f356792f608c48ab1bca519c255111103c4e5bf65a35f129022fd44",
    "predict/cells_w/robot_dog__full__withheld__pictures.md": "9264f09aff61800d3134e1150e35e2fee2a786d27fd73ea79b297d16d1e8d5e1",
    "predict/cells_w/robot_dog__tabletop__withheld__pictures.md": "465651799f1b7df1f398ea83fa9e59692543aa54a7bd7a073b806fdfdd2393e3",
    "predict/cells_w/rover_truck__full__withheld__pictures.md": "b3233a3a4b314d58360c36f05b9bb8bea7182374e7f6879b6afdfd908411fee2",
    "predict/cells_w/rover_truck__tabletop__withheld__pictures.md": "b005cd228098cb9d38fc8fd93481a31748f41bdbadfb1b6a805827e4d12eb8e8",
    "predict/cells_w/stealth_fighter__full__withheld__pictures.md": "5165eb5541e2edd3dbcd03d8f696847cf9fb1ff86e02c5baa5dce35482c3307a",
    "predict/cells_w/stealth_fighter__tabletop__withheld__pictures.md": "536359daa01d6155c54f0e9438044455fb3d270c3bd17f2a9f61dc2dc5c65521",
    "v3/cells/heavy_bomber__full__informed__pictures.md": "e56d83b34310a4985cb5f8dc692c68ad8190a07c4a05a28785669209247ffcba",
    "v3/cells/heavy_bomber__full__plain__pictures.md": "aed5433e2d239f859baefbdd6a451c66d46f5f6e0a4592cdfad3aebf7073bd0c",
    "v3/cells/heavy_bomber__full__withheld__pictures.md": "8c180d40e4f8fb52e5d2b6f1ed5c1a17c09808cd77de8de8811b0e306b51187a",
    "v3/cells/heavy_bomber__tabletop__informed__pictures.md": "3f0dca8488a0b2a3b0230b98f6969e16c3da5a61950d1dd71935aab45b641317",
    "v3/cells/heavy_bomber__tabletop__plain__pictures.md": "4b919629c493d31e016ffc6aa4b712676068d38782b8b25a0b1bc137a508da79",
    "v3/cells/heavy_bomber__tabletop__withheld__pictures.md": "2c145b4ff71dbcc5bb312ef851c012f57deb2de438fc100e9c28612929633e7c",
    "v3/cells/helicopter__full__informed__pictures.md": "d020375b76bb39c1a23fbe1b56171a963455cf43b95e4cd0d774e2800b3327c0",
    "v3/cells/helicopter__full__plain__pictures.md": "1bcf11bfec5c5a6422cbd48e563d277aacd09ae6dda3abc603b0abb9119aed60",
    "v3/cells/helicopter__full__withheld__pictures.md": "ed8a4229d202fb6d25eec33ca9b96b7bbd905941d231e67d7c09ccc0ec908f1a",
    "v3/cells/helicopter__tabletop__informed__pictures.md": "2fce95e76973bb0ca8c4b1773539b12878879a7c51712e785aab2356eb371100",
    "v3/cells/helicopter__tabletop__plain__pictures.md": "403a0b5d8b489dc1e2039f4b2e818c3e84b016d8e0b7fb46ce69611ec376cbad",
    "v3/cells/helicopter__tabletop__withheld__pictures.md": "b0ed2e06c4eb74549aac05a4832ed156d1a247a316094f038094500f5c272a36",
}
HASH_LINE = re.compile(r"^([0-9a-f]{64})\s+(\S.*)$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    counts = {"ok": 0, "MISMATCH": 0, "withheld": 0, "changed": 0, "path removed": 0, "skipped": 0}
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
                elif got == CLEANED.get(rel):
                    counts["path removed"] += 1
                    print(f"local folder path removed              {lst}  {rel}")
                else:
                    counts["MISMATCH"] += 1
                    failures.append(rel)
                    print(f"MISMATCH                               {lst}  {rel}")
    print("summary: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
