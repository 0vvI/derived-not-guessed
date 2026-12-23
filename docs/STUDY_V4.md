# Multi-family follow-up campaign (W1–W9)

[Overview](../README.md) · [Matched comparisons](COMPARISON.md) · [Validation checks](FOLLOWUP.md) · [Robot joint limits](ROBOTS.md) · [Original study](EXPERIMENTS.md)

After freezing the initial archive (`study/`, tag `v0.1-frozen`: four machines with predictions, plus a helicopter with derived settings only), a nine-wave follow-up campaign (**W1–W9**) tested whether the original findings hold under stricter evaluators, altered operating courses, new mechanism families, and fresh rigged characters. Every wave kept its protocol hashes and development/test splits separate from `study/`. Compact CSV exports in `docs/` allow offline recounting of the helicopter blind test, rover transfer runs, three-family pilot, two-biped replication, and selected W4–W9 rigged-humanoid comparisons without external assets or API calls. The CSVs cover the arms listed in their headers. Other comparisons are reported as summaries.

![Follow-up campaign overview across helicopter blind test, W4-W6 biped ablation, and W7 shoves vs static tasks.](figures/study_v4_overview.png)

## Campaign at a glance

| Wave | Scope & mechanism families | Scale / runs | Primary question | Verified headline outcome | Offline data / script |
|---|---|---:|---|---|---|
| **W1** | Aircraft (helicopter, bomber, fighter) + robot dog | 170 sets × 4 timesteps; 116,964 dog poses/side; 46 contact runs | Do evaluator artifacts explain v2/v3b verdicts? | Helicopter grid `0→13→15/20` per size; dog paired mesh collisions `2.7%` (up to `30.5 mm`); 16× stiffer ground contact flips `0/46` verdicts | [`tools/refine.py`](../tools/refine.py), [`tools/foot_clearance.py`](../tools/foot_clearance.py), [`dog_pairs.csv`](dog_pairs.csv) |
| **W2A** | Six-wheel rover on one nominal and seven modified obstacle courses | 90 arm-sizes × 8 cases × 3 timesteps (**2,160 runs**) | Do v2 rover parameters transfer to faster, loaded or staggered courses? | Derived `D` passes `2/16` under 6 tests: `2/2` nominal, `0/14` modified (`4/16` under v2 4 tests); baseline `B` `0/16` (`16/16` v2); archived v0.1 answers `38/336` | [`rover_transfer.csv`](rover_transfer.csv), [`tools/study_v4_recount.py`](../tools/study_v4_recount.py) |
| **W2B** | Controlled fixtures: struts, articulated arms, legs | 3,136 fixture test rows | Do evaluators & analytic rules pass known-answer checks? | Exposes `derive.peak_from` 12% overdamped bug (`ζ = 1.5`, unaffected for `ζ ≤ 1`); hidden stops bind only inside used travel | Summarized below |
| **W2H** | Prespecified **helicopter blind test** (14 m & 0.30 m) | 42 predictions (Gemini, GPT, Opus) + 2 derived | Does the v4 band rule resolve the helicopter and separate arms? | **Derived `2/2`, Informed `14/14`, Plain `2/14`, Withheld `0/14`** (0 inconclusive vs 29/44 under old v3 rule) | [`helicopter_blind.csv`](helicopter_blind.csv), [`tools/study_v4_recount.py`](../tools/study_v4_recount.py) |
| **W2C** | Found-asset 3-family pilot: APC, loader arm, biped | 3 assets × 2 sizes × 8 arms × 8 cases (384 arm-cases) | Does `D` beat `W` and informed `A` across mechanism families? | `D − W` mean `+0.54` (APC `0`, biped `+0.63`, loader `+1.00`); `D − A` near zero (`+0.08` on all prespecified tests, `−0.39` stated tests only) | [`pilot_families.csv`](pilot_families.csv), [`tools/study_v4_recount.py`](../tools/study_v4_recount.py) |
| **W3** | Two-biped replication (`clockwork_guardian`, `alien_humanoid`) | 2 assets × 2 sizes × 8 arms × 8 cases (256 arm-cases) | Does the pilot biped `D − W` gap replicate on two unseen bipeds? | **Did not replicate** (`+0.125`, `0`): static `D1` fails dynamically (`30/32`); geometric layer still separates `D` from `W`/`G` | [`pilot_families.csv`](pilot_families.csv), [`tools/study_v4_recount.py`](../tools/study_v4_recount.py) |
| **W4** | Five qualifying rigged humans (of 19 screened) | 5 assets × 2 sizes × 7 arms, 64 eligible C2–C8 cases | Does simulation-calibrated `D2` beat `W`, `D1` and nominal brief `A`? | `D2` passes **63/64** vs `K10` 59, Gemini `A` 42, GPT `A` 40, `D1` 0, `W` 0 (`D2 − A = +34.12 pp`, one-sided exact `p = 0.031`) | [`joint_results.csv`](joint_results.csv), [`tools/joint_results.py`](../tools/joint_results.py) |
| **W5** | Information ablation (`A → R → E → S`) on 6 rigged humans | 6 assets × 2 sizes (78 eligible C2–C8 cases; GPT text) | Does giving the predictor the full rules (`R`), measurements (`E`) or sim loop (`S`) close `D2 − A`? | **Gap closed:** `A 48/78 → R 74/78 → E 78/78 = D2 = S` (0 sim-loop violations); common-range rescore cuts `E − A` `+39.0 → +2.6 pp` | [`joint_results.csv`](joint_results.csv), [`tools/joint_results.py`](../tools/joint_results.py) |
| **W6** | Leak-checked ray-fill intake + 3 fresh rigged humans | 27 candidates re-screened; 3 new designs (40 eligible cases) | Does ray-fill expand intake, and does W5's info effect replicate? | Pool grows `6 → 9`; replicates W5 (`A 28/40 → R 38/40 → E 40/40 = D2`; common-range `E − A = +2.4 pp`) | [`joint_results.csv`](joint_results.csv), [`tools/joint_results.py`](../tools/joint_results.py) |
| **W7** | Two-sided shove + static test on all 9 rigged humans | 9 assets × 2 sizes × 11 cases (**196 feasible cells**) | Does a shove disturbance reopen a gap between `D3` and equal-info `E`? | **Unresolved:** shoves `D3 − E = +6.94 pp` (`2/0/7`, `p = 0.25`; `+1.56 pp` without deckhand); statics `−6.35 pp`; misses `D2 6, E 6, D3 10, K10 19` | [`bipeds.csv`](bipeds.csv), [`tools/paired.py`](../tools/paired.py) |
| **W8** | Garment-aware skin-weight intake on 7 rejected humans | 3 dev / 4 held-out characters | Can skin-weight leg separation qualify clothed characters? | `0/7` qualify (Q5/Q6 still bind), but audit uncovers Q3 midline-offset bug that admits `ZU14_zombie_astronaut` | Summarized below |
| **W9** | Out-of-pool test (`ZU14c`), `S1st` objective & proxy-mass audit | 1 fresh character × 2 sizes (22 feasible cells) + W7 retro | Does W7 replicate out of pool, and does `S1st` beat `D3`? | **Ceiling:** `D2, D3, K10, E, R` all pass `22/22`; `S1st` matches `D2` (`6` misses on W7); proxy legs found `1.39–1.70×` heavier than mesh fill on 6 of 9 designs | [`bipeds.csv`](bipeds.csv), [`tools/paired.py`](../tools/paired.py) |

---

## W1 · Evaluator audit (R1–R4)

Four diagnostic checks audited the `v0.1-frozen` conclusions on the unchanged simulator code:

1. **R1 — Four-resolution timestep ladder (`dt`, `dt/2`, `dt/4`, `dt/8`, 170 parameter sets).** Every stored `v3b` and fighter verdict reproduced at `(dt, dt/2)`. Moving to finer pairs `(dt/2, dt/4)` and `(dt/4, dt/8)` raised the helicopter existence grid from **0/20 → 13/20 → 15/20** passing per size (with 4 genuine failures and 1 inconclusive remaining), moved both derived helicopters from inconclusive to pass, and raised bomber plain (`13 → 14/14`) and informed (`10 → 14/14`) while leaving withheld at `1/14` (failed on F0 declared travel). The derived helicopter's peak strut fraction converged first-order (`0.7552 → 0.7280 → 0.7144 → 0.7067 → 0.7029` at `dt` through `dt/16`) toward `~0.70`, far below the `0.98` limit. See [`FOLLOWUP.md`](FOLLOWUP.md#when-the-timestep-changes-the-verdict) and [`tools/refine.py`](../tools/refine.py).
2. **R2 — Paired-leg voxel-mesh collision sweep on the robot dog.** Sweeping front and rear same-side legs simultaneously on a 5° grid (116,964 poses per side; 1 mm filled solids) showed **2.7%** of poses inside the archived derived box (`hip [−48°, +37°]`, `knee [−10°, +77°]`) collide (`3,110` FL–RL and `3,108` FR–RR poses, up to **30.5 mm** depth against the `2.72 mm` threshold). Rescoring all 44 archived dog answers dropped derived contact passes from **2/2 → 0/2** while informed answers remained **11/14** ([`docs/dog_pairs.csv`](dog_pairs.csv)). Narrowing the hip range to `[−28°, +27°]` removed the coupled collision while keeping the crouch and swing targets (further certified for the foot spheres via [`tools/foot_clearance.py`](../tools/foot_clearance.py)).
3. **R3 — Ground-contact stiffness sensitivity (`46 v3b` answers, contact time constant `×1, ×1/2, ×1/4`).** Making ground contact ~16× stiffer (`tc × 1/4`) reduced helicopter tyre sink from `36.0 mm` to `9.1 mm` (at `dt/4`; `38.0 mm` at `dt/2`) and raised the strut damper's share of impact energy from **64% → 86%** on the helicopter (`69% → 85%` on the bomber). **0 of 46 verdicts changed** (`33 pass, 0 inconclusive, 13 fail` at every stiffness).
4. **R4 — Lift-cut reference and rotation-rate check.** Cutting lift on airframe center-of-mass velocity rather than root-body velocity shifted median cut time from `0.099 τ` to `0.097 τ` and changed **0 of 46 verdicts**. The F3 rate check measured pitch (`ω_x`, 13–492× larger than roll on symmetric drops, median 65×); roll stayed at `≤ 0.018×` threshold.

![Paired-hip mesh penetration map for the 0.9 m robot dog inside the archived single-leg box.](figures/dog_coupled_mesh.png)

---

## W2A · Six-wheel rover transfer: one nominal and seven modified courses

To test whether settings tuned for the v2 course generalize, W2A ran **720 arm-cases** (90 arm-size configurations × 8 obstacle courses × 3 timesteps = **2,160 MuJoCo simulations**) using the exact v0.1 rover XML and dynamics (verified to `1e-9` on 320 metric leaves). Courses ranged from nominal (`C1`) through +10% speed (`C2`), +20% payload (`C3`), tighter log spacing (`C4`), combined boundaries (`C5–C6`), half-staggered bars (`C7`), and irregular bars (`C8`), adding two new checks: achieved/commanded speed `≥ 0.85` and payload acceleration.

| Arm family | Total arm-cases (2 sizes × 8 cases) | Pass all 6 v4 tests | Pass 4 carried-over v2 tests | Pass new speed test (`≥ 0.85`) |
|---|---:|---:|---:|---:|
| Derived `D` | 16 | **2** (`C1` only) | 4 (`C1`, `C4`) | 8 |
| Baseline `B` | 16 | **0** | **16** | 0 (`0.80–0.845`) |
| Archived `informed` (14 arms) | 112 | **10** | **110** | 11 |
| Archived `plain` (14 arms) | 112 | **19** | 27 | 77 |
| Archived `withheld` (14 arms) | 112 | **9** | 11 | 61 |
| All 42 archived v0.1 predictions | 336 | **38** (28/42 pass 0) | 148 | 149 |
| Contact/load sweep `CL` (44 arms) | 352 | 50 | 180 | 168 |

**Key lesson:** `D`'s damping was sized for a `2.62 m/s` ledge landing that did not bind (chassis speed at first landing was `0.88 m/s`; front-axle compression peaked at 56% of bump travel, and the rear axle reached 78% during the drop test); on faster, loaded, staggered, or irregular log runs, `D` repeatedly triggered the stop-strike criterion (`593` strike steps on `C2` full size). Conversely, baseline `B` and the archived `informed` answers cleared almost every course under the original 4-test suite (`16/16` and `110/112`) but fell just below the new `0.85` speed requirement. Data: [`docs/rover_transfer.csv`](rover_transfer.csv).

---

## W2B · Controlled fixtures across three mechanism families

Before expanding to unseen assets, W2B built synthetic known-answer fixtures across **struts** (1,344 test rows), **articulated arms** (1,280 rows), and **legs** (512 rows), checking reference agreement, analytic formulas, broken-answer rejection, and hidden-mechanics variants:

- **Analytic audit (`derive.peak_from`).** Strut verification uncovered a bug in the frozen overdamped formula: for `ζ > 1`, `derive.peak_from` reused the critical-damping root, producing a **12% error at `ζ = 1.5`** relative to MuJoCo (the exact overdamped root matched MuJoCo to `0.006%`). Because all frozen derived setups used `ζ ≤ 1` (worst discrepancy `0.021%`), no archived result was affected; the frozen code stays untouched and the bug is documented here.
- **Hidden mechanics (`H`) must bind to be informative.** Pre-specified hidden stops on struts (`0.6×` bump) and arm template `A2` never bound because `D` used only `0.3–4%` of stroke on struts and sagged inside the `0.03 L` band on `A2`. On legs fixtures, `B` failed coupled clearance (`L2`) wherever `D` passed while sharing the same gains.
- **Arms parity:** On arm fixtures, baseline `B` (`ζ = 0.70`) matched `D` (`ζ = 0.65`) test for test once gravity preload was included; removing preload caused `B` to sag `0.096 L` and fail `T2`.

---

## W2H · Prespecified helicopter blind test

After W1 showed the helicopter had been excluded by the v3 half-step resolution rule rather than physical infeasibility, W2H ran a prespecified blind test (`14 m` full size and `0.30 m` tabletop) across **42 fresh predictions** (18 Gemini 4 Hydrogen with 4 views, 18 GPT-6.3 Astra text-only, 6 Claude Opus 5.5 with 4 views) plus **2 derived** runs, judged by the v4 three-level band rule (`dt`, `dt/2`, `dt/4`) with the old v3 half-step rule recorded alongside.

| Condition | Total | v4 pass | v4 fail | v4 inconclusive | v3 inconclusive (old rule) | Primary failure mode (v4) |
|---|---:|---:|---:|---:|---:|---|
| Withheld (`W`, appearance + layout) | 14 | **0** | 14 | 0 | 0 | All 14 fail `v2_F0_contact` (declared travel > stroke) |
| Plain (`+` measured geometry) | 14 | **2** | 12 | 0 | 13 | All 12 fail `v2_F2_drop` (landing speed not stated in their brief) |
| Informed (`+` landing requirements) | 14 | **14** | 0 | 0 | 14 | None (Gemini `6/6`, GPT `6/6`, Opus `2/2`) |
| Derived (`D`) | 2 | **2** | 0 | 0 | 2 | None |

- **Per predictor (v4):** Gemini `W 0/6 · plain 0/6 · informed 6/6`; GPT `W 0/6 · plain 1/6 · informed 6/6`; Opus `W 0/2 · plain 1/2 · informed 2/2`. Full size and tabletop tied at `8/21` predictor passes each.
- **Evaluator impact:** The v3 half-step rule would have flagged **29 of 44** answers inconclusive (including both derived sets and all 14 informed answers); the v4 band rule resolved all 44 cleanly.
- **Interpretation:** On the helicopter, geometry alone (`plain`) was not enough: 12 of 14 answers failed the `3.05 m/s` drop, a speed their brief did not state. Geometry plus the brief (`informed 14/14`) passed every test, as did `D (2/2)`. Data: [`docs/helicopter_blind.csv`](helicopter_blind.csv).

---

## W2C & W3 · Three-family found pilot and two-biped replication

W2C tested three distinct found hero assets across three mechanism families—**APC UGV** (wheeled), **Loader Crane** (articulated arm), and **2.1 m Enforcer Biped** (legs)—followed by **W3**, a replication on two unseen found bipeds (**`alien_humanoid`** `2.2 m` and **`clockwork_guardian`** `4.0 m`). Entries below report changed cases passed (`C2–C8`, out of 7) plus nominal `C1` (`P` pass / `F` fail), shown as `full / tabletop`:

| Study & asset (family) | `D` | `B` | Gemini `A` | GPT `A` | Plain `G` (Gem, GPT) | Withheld `W` (Gem, GPT) |
|---|---|---|---|---|---|---|
| **W2C** `ai_apc_ugv` (wheeled, 6 prespecified tests) | `0F / 0F` | `2F / 2F` | `0F / 0F` | `0F / 0F` | `0F, 0F / 0F, 1F` | `0F, 0F / 0F, 0F` |
| **W2C** `ai_apc_ugv` (4 v2 tests, secondary) | `0F / 0F` | `3F / 3F` | `7P / 7P` | `7P / 7P` | `0F, 0F / 0F, 1F` | `0F, 0F / 0F, 0F` |
| **W2C** `ai_loader_crane` (articulated arm) | `7P / 7P` | `7P / 7P` | `5P / 7P` | `6P / 7P` | `0F, 0F / 0F, 0F` | `0F, 0F / 0F, 0F` |
| **W2C** `ai_biped_enforcer` (legs) | `4P / 4P` | `4P / 4P` | `6P / 0F` | `5P / 2F` | `0F, 0F / 0F, 0F` | `0F, 0F / 0F, 0F` |
| **W3** `alien_humanoid` (legs, `2.2 m`) | `1F / 1F` | `1F / 1F` | `6P / 0F` | `0F / 0F` | `0F, 0F / 0F, 0F` | `0F, 0F / 0F, 0F` |
| **W3** `clockwork_guardian` (legs, `4.0 m`) | `0F / 0F` | `0F / 0F` | `2F / 0F` | `0F / 0F` | `0F, 0F / 0F, 0F` | `0F, 0F / 0F, 0F` |

**What W2C and W3 exposed:**
1. **Unstated tests distort `D − A`.** In W2C, `D − W` averaged `+0.54` (biped `+0.63`, loader `+1.00`, APC `0`), whereas `D − A` averaged `+0.08` on all prespecified tests and dropped to **`−0.39`** when evaluated only on requirements actually stated in the informed brief (APC speed/payload and biped torque caps had been omitted from `A`).
2. **Scale consistency of `D`.** Across all five machines, `D` produced identical verdicts at full and `0.30 m` tabletop sizes by Froude scaling, whereas informed biped predictions lost cases at tabletop scale (`6P, 5P → 0F, 2F` on Enforcer; `6P → 0F` on `alien_humanoid`).
3. **Why static biped gains (`D1`) collapsed in W3.** The W2C biped `D − W` gap did not replicate (`+0.125` on `alien_humanoid`, `0` on `clockwork_guardian`). `D1` passed every geometric check (`32/32`) while `W` and `G` failed `L1` collisions (`0/128`), but `D1`'s static hip gain on the `4.0 m` guardian (`kp_hip = 344 N·m/rad`) sat below the trunk's per-hip gravity stiffness (`m·g·h / 2 ≈ 495 N·m/rad`), causing a `50.9°` collapse. A development mechanism probe confirmed stiffness was short at both hip and knee (`k×10` passed every dev case), motivating simulation-calibrated `D2` in W4.
4. **Brief-rounding and mass-ratio effects in W3.** Stating crouch targets in whole degrees (`38°` for `38.1°`) caused literal `gpt:A` answers to fail `L3` by `0.1°`; meanwhile, `149` of `150` failing predictor `L4` rows were torque-cap violations strongly sorted by predicted-to-chassis mass ratio (`≥ 2.5×` failed nearly every case). Data: [`docs/pilot_families.csv`](pilot_families.csv).

---

## W4–W6 · Calibrated gains (`D2`) and information ablation on rigged humans

To separate **geometry**, **explicit requirements**, and **simulation calibration** across multiple independent designs, W4–W6 screened 27 rigged humanoid characters using frozen intake gates (`Q1–Q6`).

- **W4 (5 qualifying designs of 19: `N01_pale_alien`, `N02A_city_man`, `N04_police_officer`, `U03_galley_oarsman`, `act_smuggler`; 64 eligible `C2–C8` cases):**
  - `D2` kept `D1`'s collision-free ranges and masses and selected a single stiffness multiplier `λ` (`15–30`) by simulating unloaded stance and crouch.
  - Prespecified primary `H4.1 (D2 − W)` = **`+98.3 pp`** (`5/0/0`, one-sided exact Wilcoxon `p = 0.031`); `H4.2 (D2 − A)` = **`+34.12 pp`** (`5/0/0`, `p = 0.031`, `D2 63/64` vs `K10 59/64`, Gemini `A 42/64`, GPT `A 40/64`, `D1 0/64`, `W 0/64`).
- **W5 (6 designs — added `EG12_power`; 78 eligible `C2–C8` cases, 90 `C1–C8`; GPT text stage):**
  - Progressive arms: `A` (W4 nominal brief) → `R` (+ full tests & case families) → `E` (+ measured masses & collision-free ranges) → `S` (`E` + up to 6 rounds of a simulator feedback loop).
  - **Result (`C2–C8`):** `A 48/78` → `R 74/78` (`+33.8 pp`, `p = 0.031`) → **`E 78/78` = `D2 78/78` = `S 78/78`** (`D2 − E = 0`, gap closed). Across all 12 `S` cells, every one of the 23 tested candidates satisfied every limit on the first check (0 violations reported).
  - **Rescore decomposition:** Holding masses fixed cut `E − A` from `+39.01 pp` to `+30.1 pp`; replacing both masses and joint ranges with shared values collapsed `E − A` to **`+2.58 pp`**, showing that explicit ranges and masses—not controller gain differences—drove almost the entire gap.
- **W6 (Leak-checked ray-fill intake + 3 fresh characters: `H04_craftsman_porter`, `zsa_fisherman`, held-out `zs_skeleton_deckhand`; 40 eligible `C2–C8` cases):**
  - Replacing the leaking 3D voxel fill with a leak-checked ray fill where needed expanded the qualified pool from **6 → 9** characters (leaving all 6 W4/W5 qualifiers unchanged).
  - **Replication (`C2–C8`):** `A 28/40` → `R 38/40` (`+25.4 pp`, `3/0/0`) → **`E 40/40` = `D2 40/40`** (`E − A = +30.2 pp`, `3/0/0`). Under the common-range rescore, `E − A` dropped to **`+2.38 pp`**.

Exported per-case outcomes and recount script: [`docs/joint_results.csv`](joint_results.csv), [`tools/joint_results.py`](../tools/joint_results.py), and [`docs/COMPARISON.md`](COMPARISON.md#joint-limits-and-controller-gains).

---

## W7 · Two-sided shove test on all nine rigged humans

Because W5–W6 reached a ceiling (`D2 = E = 100%`) on static poses, W7 added **four horizontal shove disturbances** (`C9–C12`, including a slow backward shove `C12`) alongside the 7 static cases (`C2–C8`) across all 9 qualified designs and 2 sizes (**196 feasible cells**: 70 shoves + 126 statics). A new simulator-tuned arm **`D3`** searched a wider stiffness ladder (up to `1000×`) maximizing worst-case margin over calibration corners plus the largest shove, competing against `D2`, `K10`, and GPT arms `A`, `R`, `E` (plus archived no-shove `old:E` / `old:A` answers).

| Arm | Shove misses (of 70) | Static misses (of 126) | Combined misses (of 196) | Notes |
|---|---:|---:|---:|---|
| **`D2`** (stance + crouch) | 4 | 2 | **6** | Tied lowest overall misses |
| **`GPT E`** (equal info) | 6 | **0** | **6** | `5` misses under mass-fixed/common rescore |
| **`D3`** (shove-tuned) | **2** | 8 | 10 | Gains 2 shoves on deckhand; loses 8 droop cells |
| **`GPT R`** (rules, no meas.) | 7 | 5 | 12 | `8` misses under common rescore |
| **`K10`** (fixed high gain) | 4 | 15 | 19 | Static crouch-hold droop misses |
| **`GPT A`** (nominal brief) | 12 | 42 | 54 | `6` misses under common rescore |
| `old:E` (W5/W6, no shove) | 10 | 0 | 10 | Every shove failure is torque |

- **Primary contrast `H7.1 (D3 − E, shoves)` = `+6.94 pp`** (`2 wins, 0 losses, 7 ties`, exact Wilcoxon `p = 0.25`, **unresolved**). Removing the single tightest character (`zs_skeleton_deckhand`, which accounts for 80% of the sum) reduces the mean lead to **`+1.56 pp`**.
- **Static tradeoff:** `D3 − E` on statics was **`−6.35 pp`** (`0/3/6`, `p = 0.25`): calibrating on the largest shove capped `D3`'s stiffness on `N04`, `U03` and `zs_skeleton_deckhand`, causing 8 static droop failures (`C6`/`C3`) while `E` missed `0`. On `zs_skeleton_deckhand`, stiff probes (`k30`, `k100`, `D2`) passed `C6` while soft probes (`k5`, `k10`, `D3`) passed `C9`, exposing an inherent one-multiplier tradeoff.

Exported per-case outcomes and recount script: [`docs/bipeds.csv`](bipeds.csv), [`tools/paired.py`](../tools/paired.py), and [`docs/FOLLOWUP.md`](FOLLOWUP.md#what-happens-with-comparable-inputs).

---

## W8 & W9 · Garment-aware intake, out-of-pool ceiling (`ZU14c`), `S1st`, and proxy-mass audit

- **W8 — Garment-aware skin-weight intake (7 rejected clothed humans, split 3 dev / 4 held-out):** Assigning vertices to legs only when leg skin weight `≥ 0.8` cleared knee-level garment bridges on **6 of 7** characters (`5 of 7` passed `Q3`), but **0 of 7 qualified** overall because clothing still failed whole-mesh fill (`Q5`, 5 of 7) and inflated thigh capsules (`Q6`). Crucially, the post-run audit caught a **frame-centering bug** in `Q3` (the separation zone was centered at `y = 0` rather than the rig's hip midline): fixing the zone center admitted **`ZU14_zombie_astronaut`** (1.80 m, `142.9 kg` clothed proxy) without altering any W7 asset.
- **W9 — Out-of-pool replication on `ZU14c` (22 feasible `C2–C12` cells):** `D2`, `D3`, `K10`, `GPT E`, and `GPT R` all passed **22/22** feasible cells (`0` misses across every reading; `A` missed `4` static cells). By the prespecified ceiling rule, `ZU14c` carries no discriminating signal on W7's contrast—confirming that future studies must calibrate task difficulty on development sets so designs avoid ceiling effects.
- **W9 — `S1st` ("statics-first") objective:** Selecting the smallest `D3`-ladder rung satisfying all static corners produced identical picks to `D2` on `ZU14c` (`λ = 3`) and retrospectively matched `D2` across W7's nine designs (**6 misses** vs `D3`'s 10; better than `D2` on `N02A`, worse on `U03` tabletop).
- **W9 — Proxy-mass bias audit:** Comparing proxy segment masses against the mesh's own below-hip fill revealed that capsule end-caps and oversized foot boxes made each proxy leg **`1.39–1.70×` heavier** than the mesh fill on 6 of 9 designs—whereas `GPT A`'s human-like mass splits tracked the mesh proportions more closely than the proxy chassis did.

---

## Reproduce offline recounts

The following recounts and checks run offline, with no external assets or API keys. W2B and W8 are reported as summaries only.

```sh
python tools/study_v4_recount.py   # W2H helicopter blind (44), W2A rover transfer (720), W2C & W3 pilots (640)
python tools/joint_results.py      # W4-W6 rigged-biped ablation (196 rows, 182 eligible cases)
python tools/paired.py             # W7 + W9 shove & static recount (220 rows, 218 feasible cases)
python tools/refine.py             # W1 helicopter timestep refinement (4 resolutions)
python tools/foot_clearance.py     # W1 paired dog foot collision & continuous bound
python tools/plot_study_v4.py      # regenerate docs/figures/study_v4_overview.png
```

With the original run folders (not in this repository), these commands compare regenerated CSV exports against the shipped tables:

```sh
python tools/study_v4_recount.py --source PATH_TO_RUNS --check
python tools/joint_results.py --source PATH_TO_RUNS | cmp - docs/joint_results.csv
python tools/paired.py --source PATH_TO_RUNS | cmp - docs/bipeds.csv
```
