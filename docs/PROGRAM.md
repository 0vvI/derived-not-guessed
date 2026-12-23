# Full research record

[Overview](../README.md)

This page keeps the earlier studies, including null results and corrections. The later [six-model quadruped audit](QUADRUPEDS.md) is separate. This page was the README until 21 December 2026. "Prespecified" here means that the tests were fixed in a local file before the run. Nothing was filed with an outside registry. Older files that say "pre-registered" mean the same thing. Counts such as 14/14 are repeated answers or load cases on a few designs. They are not independent machines, and they do not show a general advantage for either approach.

**Physical parameters for generated 3D machines: when does deriving them from geometry and load constraints beat letting an AI model guess—and when does the simulator test itself hide the failure?**

This repository collects a multi-stage MuJoCo simulation, geometry-verification and LLM parameter-estimation program spanning **20 3D machines and rigged characters across four mechanism families** (wheeled vehicles, aircraft landing gear, articulated arms, and legged robots/bipeds), from the frozen initial archive (`v1`–`v3b`) through a nine-wave follow-up campaign (`W1`–`W9`), mass-matched ablations, and fresh robot joint-limit checks.

[Program at a glance](#program-at-a-glance) · [Robot dog](#1-robot-dog) · [Humanoid](#2-humanoid) · [Six-wheel rover](#3-six-wheel-rover) · [Aircraft & timestep tests](#4-aircraft-landing-gear-lift-model-blind-tests--timestep-convergence) · [Multi-family campaign (W1–W9)](#5-multi-family--rigged-biped-campaign-w1w9) · [Original study & demo](#6-original-study-overview--walkthrough) · [Reproduce](#reproduce)

---

## Program at a glance

Each study track uses its own protocol and denominator; counts are kept strictly separate rather than pooled.

| Track | Assets & families | Scope | Key finding | Report & data |
|---|---|---|---|---|
| **Core & blind study (`v1`–`v3b`)** | Rover (7 m), Fighter (18 m), Dog (0.9 m), Bomber (28 m), Helicopter (14 m) | 178 scored configs (Gemini, GPT, Opus + derived), 2 scales, frozen hashes | Repaired `v2`: derived `6/6` vs withheld `5/42`, plain `18/42`, informed `37/42` (+1 inc.). Blind bomber `v3b`: `W 1/14`, `plain 13/14`, `derived 2/2`. Fighter gap came from lift-model artifact (`27/44` pass under `v2`, `44/44` under `v3b`). | [EXPERIMENTS.md](EXPERIMENTS.md) · [RESULTS.md](RESULTS.md) · [demo.mp4](../media/demo.mp4) |
| **Paired-leg & Humanoid limits** | Robot dog (0.9 m), Enforcer humanoid (2.1 m) | Paired-leg kinematics + continuous bound; 2D sagittal proxy; 24 Claude 5.5 text checks | Single-leg dog check hid **80.6 mm** foot overlap; paired range keeps **>8 mm** proven gap. Humanoid derived knee `78.6°` (`2.45 mm`) vs Sonnet #1 `130°` (`100.75 mm`); Claude 5.5 text-only: `0/6 → 6/6` humanoid, `0/6 → 2/6*` dog. | [ROBOTS.md](ROBOTS.md) · [FOLLOWUP.md](FOLLOWUP.md) · [checks.csv](robots/checks.csv) |
| **Rover mass-matched ablation** | Six-wheel rover (7 m & 0.30 m) | 42 archived predictions → 170 mass-fixed replays × 2 timesteps | Appearance-based setups rise **3 → 6 → 11 → 14 / 14** as travel, springs, and matched dampers replace predicted settings; damping alone drops to `5/14`. Full-brief predictions already pass **14/14**. | [COMPARISON.md](COMPARISON.md) · [rover_swaps.csv](rover_swaps.csv) |
| **W1–W2H Validation & blind helicopter** | Helicopter, Bomber, Fighter, Dog, Rover (8 courses), 3 fixture families | 170 sets × 4 timesteps; 2,160 rover transfer runs; 44 blind helicopter runs | Finer timestep pairs move the helicopter grid **0 → 13 → 15 / 20** at each size. Prespecified W2H helicopter blind test: **Withheld `0/14`, Plain `2/14`, Informed `14/14`, Derived `2/2`** (`0` inconclusive). Rover `D` does not transfer: it passes the nominal course (`2/2`) and none of the seven modified ones (`0/14`) under 6 tests. | [STUDY_V4.md](STUDY_V4.md) · [helicopter_blind.csv](helicopter_blind.csv) · [rover_transfer.csv](rover_transfer.csv) |
| **W2C–W3 Multi-family pilot & replication** | APC (wheeled), Loader (arm), Enforcer, Alien humanoid, Clockwork guardian | 5 found assets × 2 sizes × 8 arms × 8 cases (**640 arm-cases**) | Geometry separates `D` from `W`/`G`, but static `D1` biped gains fail dynamically (`30/32` in W3; gravity stiffness exceeds hip `kp`). `D` gives the same verdicts at 30 cm, while informed biped predictions lose cases. | [STUDY_V4.md](STUDY_V4.md#w2c--w3--three-family-found-pilot-and-two-biped-replication) · [pilot_families.csv](pilot_families.csv) |
| **W4–W6 Rigged-biped ablation** | 9 qualifying rigged humans (of 27 screened) | 182 eligible `C2–C8` cases across W4 (5), W5 (6), W6 (3) | Calibrated `D2` beats nominal brief `A` (`+34.12 pp` over five designs, one-sided `p = 0.031`). Giving GPT full rules (`R`) and measured geometry (`E`) closes the gap (**`A 76/118 → R 112/118 → E 118/118 = D2`**); common-range rescore cuts `E − A` to `+2.4–2.6 pp`. | [COMPARISON.md](COMPARISON.md#joint-limits-and-controller-gains) · [STUDY_V4.md](STUDY_V4.md#w4w6--calibrated-gains-d2-and-information-ablation-on-rigged-humans) · [joint_results.csv](joint_results.csv) |
| **W7–W9 Shoves, intake & ceiling** | 9 rigged humans + 7 clothed rejections + `ZU14c` out-of-pool | 196 W7 feasible cells (70 shoves + 126 statics); 22 W9 cells | Shove contrast `D3 − E = +6.94 pp` (`2/0/7`, `p = 0.25`, **unresolved**; `+1.56 pp` without deckhand) while `D3` loses 8 static cells (`D2 6, E 6, D3 10, K10 19` misses). W8 exposes a Q3 frame bug; W9 hits a `22/22` ceiling and finds `1.39–1.70×` leg-heavy proxy mass bias on six of nine designs. | [FOLLOWUP.md](FOLLOWUP.md#what-happens-with-comparable-inputs) · [STUDY_V4.md](STUDY_V4.md#w7--two-sided-shove-test-on-all-nine-rigged-humans) · [bipeds.csv](bipeds.csv) |

---

## 1. Robot dog

**Watch the front and rear feet on the same side.** On the left, each leg passes the archived single-leg check in isolation. Move both legs together and the foot spheres overlap by **80.6 mm** (centers 0.103 mm apart). On the right, the closest sampled pose leaves a **14.1 mm gap**.

<img src="../media/dog-clearance.gif" width="840" alt="Two views of the 0.9 m robot dog. The highlighted foot circles nearly coincide on the left and stay apart on the right.">

Checking both legs together narrowed the hip range from −48°…+37° to −28°…+27°. The dog keeps the required crouch and swing while giving up 30° of hip motion. Even between half-degree samples, the same-side foot spheres stay **more than 8 mm apart** at full size via an arc-length bound, since tightened to [more than 13 mm](QUADRUPEDS.md#the-generated-dog-checked-again) (covering those spheres only). In the separate W1 voxel-mesh sweep (`116,964` poses/side), **2.7%** of poses inside the archived derived box collided (up to `30.5 mm` depth), dropping derived contact passes from `2/2` to `0/2` while informed answers stayed at `11/14`.

[Dog clip](../media/dog-clearance.mp4) · [Paired-foot diagram](figures/foot_clearance.png) · [Single-leg contact map](figures/dog_contact.png) · [Paired mesh map](figures/dog_coupled_mesh.png) · [Correction & details](ROBOTS.md#1-robot-dog-09-m-erratum-and-paired-leg-clearance) · [How the bound works](FOLLOWUP.md#two-legs-moving-together)

---

## 2. Humanoid

**Watch where the shin meets the thigh.** At the same hip angle (`+17.2°`), the derived knee limit of **78.6°** gives `2.45 mm` of overlap in a 2D sagittal side view (within the `4.20 mm` allowance). The first Sonnet appearance estimate of **130°** gives **100.75 mm** at the pose shown (`145.57 mm` across its full declared box).

<img src="../media/humanoid-knee.gif" width="840" alt="The 2.1 m humanoid bends its knee to the derived limit on the left and the predicted limit on the right. The right shin crosses into the thigh proxy.">

The 2D collision proxy also allows the knee to extend to **−108°** because it lacks a mechanical stop—so a contact check on this proxy is not an anatomical or actuator limit.

### Exploratory Claude 5.5 text-only joint-limit check

Both robot tests require the crouch and swing poses as well as collision checks (**poses only**; neither tests balance or walking).

| Passing predictions | Appearance described in text | Added dimensions and pose targets |
|---|---:|---:|
| Robot dog | 0/6 | 2/6\* |
| Humanoid | 0/6 | 6/6 |

Each group contains three Sonnet and three Opus answers (Claude 5.5). \*All six detailed dog prompts exhausted the initial 2,000-token cap (`0/6` parseable JSON) and were retried identically at 12,000 tokens (all 30 calls archived in [`docs/robots/provenance.json`](robots/provenance.json)). These small exploratory samples support no model ranking. [Prompts, results and caveats](ROBOTS.md)

---

## 3. Six-wheel rover

**Watch the dashed line at 100% suspension travel.** The derived setup peaked at **92%**. One text-only GPT appearance estimate reached **104%**, past the nominal soft stop.

<img src="../media/rover-comparison.gif" width="840" alt="Two 7 m rover simulations crossing bars. The lower trace crosses the travel limit.">

The clip compares two complete setups. In a separate **mass-matched replay** across all 42 archived rover predictions, we kept each prediction’s masses fixed and replaced suspension settings in stages. On the revised v2 MuJoCo course, **3 of 14** appearance-based setups passed initially and **all 14** passed after the final change:

<img src="figures/rover_replay.svg" width="610" alt="Passes out of 14. Original predictions 3, plus measured travel 6, plus derived springs 11, plus matched dampers 14.">

Order matters: with measured travel and the original springs, replacing only the dampers gave `5/14` (losing 8 passes across all 42 answers). Predictions given measured geometry already passed `9/14`; with geometry and task requirements they passed **14/14 before any changes**.

**Transfer across modified courses (W2A, 2,160 runs):** Testing 90 rover arm-size configurations across one nominal course and seven modified ones (speed, payload, tighter/staggered/irregular logs) showed that `D`'s ledge-drop damping does not transfer well: `D` passed **2/16** arm-cases under the 6 prespecified tests, both on the nominal course, and **0/14** on the modified ones (`4/16` under the 4 v2 tests), baseline `B` passed **0/16** (`16/16` v2, missing the `0.85` speed threshold at `0.80–0.845`), and archived v0.1 predictions passed **38/336** (`28/42` arms passed 0 cases).

[Rover clip](../media/rover-comparison.mp4) · [Matched comparisons](COMPARISON.md) · [42 matched replays](rover_swaps.csv) · [W2A course transfer](STUDY_V4.md#w2a--six-wheel-rover-transfer-one-nominal-and-seven-modified-courses) · [W2A CSV](rover_transfer.csv)

---

## 4. Aircraft landing gear: lift model, blind tests & timestep convergence

The aircraft tests revealed two decisive evaluator effects—one from the **load model** and one from **numerical resolution**—alongside two blind tests on unseen airframes:

<img src="../media/fighter_artefact.gif" width="840" alt="Same fighter answer under two drop tests: v2 above where holding lift causes a second hard drop and failure; v3b below where cutting lift after touchdown makes it pass.">

- **Fighter lift-model artefact (18 m):** Under `v2`, 12 of 14 withheld answers failed because lift `= weight` was held for `1.5 τ`, floating the airframe upward off its springs and dropping it hard a second time. Cutting lift when descent first stops (`v3b`) raised fighter passes from **27/44 to 44/44**, withheld guesses included (`2/14 → 14/14`) ([lift clip](../media/fighter_lift_artefact.mp4) · [strut traces](figures/lift_artefact.png)).
- **Blind bomber test (`v3b`, 28 m):** 13 of 14 withheld answers failed on a single geometric check (`F0`): declaring main-gear travel of `1.2–2.8×` the measured stroke. In their drops, peak compression above the pictured position stayed below 56% of the measured stroke. That separation also depended on measurement: two careful stroke readings differed by `2.7×`, and taking the larger reading per gear raised withheld passes from `1/14` to `10/14` ([bomber envelope figure](figures/bomber_envelope.png)).
- **Helicopter timestep convergence (`W1`) & blind test (`W2H`, 14 m):** Under `v3b`'s coarse `(dt, dt/2)` 2% rule, the helicopter existence grid scored **0/20** (18 inconclusive) and was excluded. Refining to `(dt/2, dt/4)` and `(dt/4, dt/8)` raised passes to **13/20 → 15/20** per size (and moved bomber plain `13 → 14/14`, informed `10 → 14/14`). Running the prespecified **W2H helicopter blind test** (42 predictions from Gemini, GPT, Opus + 2 derived) under the v4 three-level band rule yielded **Withheld `0/14` (all `F0`), Plain `2/14` (12 fail `F2` drop), Informed `14/14`, Derived `2/2`** (`0` inconclusive vs `29/44` under the old `v3` rule). Increasing ground-contact stiffness 16× (`W1B`) raised strut-damper energy share from `64% → 86%` while flipping **0 of 46** verdicts.

[Timestep study](FOLLOWUP.md#when-the-timestep-changes-the-verdict) · [W2H blind helicopter record](STUDY_V4.md#w2h--prespecified-helicopter-blind-test) · [W2H CSV](helicopter_blind.csv)

---

## 5. Multi-family & rigged-biped campaign (`W1–W9`)

Following `v0.1-frozen`, nine waves expanded testing to **articulated arms**, **wheeled UGVs**, **controlled fixtures**, and **13 additional found and rigged bipeds**, progressively testing what actually drives parameter quality:

<img src="figures/study_v4_overview.png" width="880" alt="Three-panel overview of the W1-W9 campaign: W2H helicopter blind test, W4-W6 rigged-biped information ablation, and W7 shoves vs static task misses.">

- **Controlled fixtures (`W2B`) & 3-family found pilot (`W2C`):** Synthetic struts, arms, and legs fixtures caught a `12%` overdamped bug in frozen `derive.peak_from` at `ζ = 1.5` (unaffected for `ζ ≤ 1`, `0.021%`). Across three found assets (`ai_apc_ugv`, `ai_loader_crane`, `ai_biped_enforcer`), `D` stayed Froude-invariant across full and `0.30 m` scales and beat `W` (`+0.54` mean), but showed no general edge over informed `A` once unstated brief tests were accounted for (`+0.08` on all prespecified tests, `−0.39` stated tests only).
- **Two-biped replication (`W3`) & calibrated `D2` (`W4`):** Static `D1` gains failed dynamically on `clockwork_guardian` (`4.0 m`) and `alien_humanoid` (`2.2 m`) because static hip `kp` fell below trunk gravity stiffness (`344` vs `495 N·m/rad` on the guardian). Adding simulation calibration on unloaded stance and crouch (`D2`) across **5 qualifying rigged humans** (`W4`, 64 eligible cases) raised passes to **63/64** vs `K10 59`, Gemini `A 42`, GPT `A 40`, `D1 0`, `W 0` (`D2 − A = +34.12 pp`, one-sided `p = 0.031`, five designs).
- **Information ablation (`W5` on 6 humans; `W6` ray-fill intake + 3 fresh humans):** Giving GPT the full test rules (`R`) and then measured masses and ranges (`E`) completely closed the gap (**W5:** `A 48/78 → R 74/78 → E 78/78 = D2 = S`; **W6:** `A 28/40 → R 38/40 → E 40/40 = D2`). Replacing masses and ranges with shared values collapsed `E − A` from `+39.01 / +30.16 pp` to **`+2.58 / +2.38 pp`**.
- **Two-sided shoves (`W7`), garment intake (`W8`) & out-of-pool ceiling (`W9`):** Adding horizontal shoves across all **9 rigged humans** (`196` feasible cells) left the shove-tuned `D3 − E` contrast **unresolved** (`+6.94 pp`, 2 wins and 7 ties, `p = 0.25`; `+1.56 pp` without `zs_skeleton_deckhand`) while costing `D3` 8 static droop cells (`D2 6, E 6, D3 10, K10 19` total misses). `W8`'s garment-aware skin-weight intake qualified `0/7` clothed characters directly but uncovered a `Q3` midline-offset bug that admitted `ZU14_zombie_astronaut`; in `W9`, `ZU14c` hit a `22/22` ceiling across `D2, D3, K10, E, R`, `S1st` matched `D2` (`6` misses on W7), and a mass audit exposed `1.39–1.70×` leg-heavy capsule/foot-box bias relative to mesh fill on six of nine designs.

[Full W1–W9 campaign report](STUDY_V4.md) · [W4–W6 data](joint_results.csv) · [W7 & W9 data](bipeds.csv) · [W2C & W3 data](pilot_families.csv)

---

## 6. Original study overview & walkthrough

<img src="figures/main_result.png" width="760" alt="Pass share by condition across v1, v2 and v3b test versions.">

- **Full walkthrough video:** [`media/demo.mp4`](../media/demo.mp4) (103 s Blender EEVEE walkthrough of the original rover, fighter and single-leg dog tests; its counts predate the paired-leg and timestep checks).
- **Offline interactive 3-case viewer:** Run `python tools/make_viewer.py --start dog` and open `scratch/Derived-not-guessed.html` to scrub the Robot dog, Humanoid and Rover comparisons offline with live condition switches.

---

## What the full program establishes

1. **Better-informed predictions passed more often.** Across the rover (`3 → 14/14`), helicopter (`0 → 14/14`), humanoid (`0 → 6/6`), and 9 rigged bipeds (`W5/W6`: `76 → 118/118`), answers given measured geometry and task constraints passed far more often than answers given appearance or a nominal brief. These comparisons changed several things at once, so they do not isolate one cause. Matched-input derivation has not demonstrated a general advantage over equally informed predictors (`W7` unresolved at `p = 0.25`).
2. **The geometry checks were incomplete.** Single-leg clearance missed an `80.6 mm` paired-leg dog collision; 2D contact checks produced a `−108°` knee hyperextension artifact without mechanical stops; static `D1` gains collapsed under trunk gravity stiffness; and on six of nine designs, capsule proxies gave biped legs `1.39–1.70×` the mass of a mesh-fill estimate.
3. **The evaluator itself can manufacture verdicts.** Lift-release timing flipped `17/44` fighter outcomes (`27/44` passed before, `44/44` after), the coarse timestep pair left `18/20` helicopter settings inconclusive and passed none, while the finest pair passed `15/20`, rounding a crouch target in the brief (`38.1°` to `38°`) failed answers that copied it, and course shifts exposed poor rover transfer (`0/14` on modified courses).
4. **Scope.** These are exploratory simulation studies without physical hardware validation.

---

## Documentation & dataset index

| Document / Archive | Contents |
|---|---|
| [`docs/ROBOTS.md`](ROBOTS.md) | Robot dog paired-leg erratum, 2.1 m Enforcer 2D sagittal proxy, 24 Claude 5.5 text checks & 30-call provenance |
| [`docs/COMPARISON.md`](COMPARISON.md) | Mass-matched rover suspension swaps (`docs/rover_swaps.csv`) and W4–W6 biped recount (`docs/joint_results.csv`) |
| [`docs/FOLLOWUP.md`](FOLLOWUP.md) | Paired-leg continuous clearance bound, helicopter timestep refinement, and W7/W9 biped recount (`docs/bipeds.csv`) |
| [`docs/STUDY_V4.md`](STUDY_V4.md) | Complete W1–W9 campaign: R1–R4 audit, W2A rover transfer, W2B fixtures, W2H blind helicopter, W2C/W3 pilots, W4–W9 |
| [`docs/EXPERIMENTS.md`](EXPERIMENTS.md) | Original `v1`–`v3b` study record, archived replay layout, figures, clips and limits |
| [`docs/RESULTS.md`](RESULTS.md) · [`PREREGISTRATION.md`](PREREGISTRATION.md) · [`DEVIATIONS.md`](DEVIATIONS.md) | Frozen protocol records, full `v1`–`v3b` tables, attribution swaps, and deviations (`D-1`–`D-13`, `V3-D1`) |

---

## Reproduce

With Python 3.12 in a virtual environment, run from the repository root (no API keys or external meshes required):

```sh
pip install -r requirements.txt
python tools/rover_swaps.py          # 42 matched rover replays (docs/rover_swaps.csv)
python tools/robot_checks.py         # re-score 24 saved dog & humanoid predictions
python tools/study_v4_recount.py     # recount W2H helicopter (44), W2A rover transfer (720) & W2C/W3 pilots (640)
python tools/joint_results.py        # recount W4-W6 rigged-biped ablation (182 eligible cases)
python tools/paired.py               # recount W7 + W9 shove & static outcomes (218 feasible cases)
python tools/foot_clearance.py       # verify dog paired-foot overlap (-80.63 mm vs +14.12 mm / >8 mm bound)
python tools/check_hashes.py         # verify frozen hashes, except 30 path-redacted prompts checked against publication hashes (see docs/DEVIATIONS.md)
python tools/make_viewer.py --start dog   # build offline 3-case HTML showcase (scratch/Derived-not-guessed.html)
python -m pytest -q                  # fast test suite (set RUN_SLOW=1 for full MuJoCo regressions)
```

For full simulation replays of the frozen `v2` (`132`) and `v3b` (`46`) archives plus the 4-resolution helicopter refinement (`86` configs), see [EXPERIMENTS.md#reproduce](EXPERIMENTS.md#reproduce).

[MIT code](../LICENSE) · [CC BY 4.0 text, figures and media](../LICENSE-docs)
