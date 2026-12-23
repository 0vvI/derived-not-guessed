# Robot dog and humanoid joint limits

[Overview](../README.md) · [Rover comparison](COMPARISON.md) · [Validation checks](FOLLOWUP.md) · [Scored table](robots/checks.csv) · [API provenance](robots/provenance.json)

The dog test asks whether two feet can collide when each leg passes on its own. The humanoid test asks how far a knee can bend before the shin overlaps the thigh. Both are post-hoc pose studies. We also scored 24 text-only Claude 5.5 predictions. **This check is separate from the archived v1–v3b study (`study/`, tag `v0.1-frozen`) and is not pooled with the Rover matched-swap experiment.** In CSV and JSON files, `android` identifies the 2.1 m Enforcer humanoid.

---

## 1. Robot dog (0.9 m): erratum and paired-leg clearance

<img src="../media/dog-clearance.gif" width="760" alt="Side-by-side Blender pose sweep of the 0.9 m robot dog. Left, Single-leg limits: same-side front and rear feet overlap by 80.6 mm. Right, Paired limits: same-side feet keep 14.1 mm of sampled clearance.">

**Erratum to v0.1/v2.** The archived D1 sweep moved one leg at a time with its neighbors held at rest, producing a derived hip range of `[−48°, +37°]` (span `85°`) and knee range `[−10°, +77°]`. Inside those independent hip limits, moving both same-side legs together puts the left front and rear spherical feet (`r = 40.4 mm`) into **80.63 mm of overlap** (centers 0.103 mm apart; [closest pose](../tools/foot_clearance.py)).

**Paired-leg fix and range cost.** Narrowing the hip range to `[−28°, +27°]` (span `55°`, keeping knees at `[−10°, +77°]`) preserves the required ¾-height crouch and ±20° swing while yielding **+14.12 mm of sampled clearance** on a 0.5° grid and **over 8.0 mm of continuous clearance** at full scale, since tightened to [over 13 mm](QUADRUPEDS.md#the-generated-dog-checked-again) (via the conservative arc-length bound in [FOLLOWUP.md](FOLLOWUP.md#two-legs-moving-together)). The range drops by 30° because independent box limits must exclude the worst-case combination of opposite hip extremes; a gait-phase-coupled limit would be less conservative.

The [comparison clip](../media/dog-clearance.mp4) interpolates from the rest pose to each range’s closest sampled same-side foot pair using `mj_forward` in [tools/dog_motion.py](../tools/dog_motion.py). It is a kinematic pose sweep, not a gait or dynamics simulation.

---

## 2. Humanoid (2.1 m Enforcer): 2D sagittal proxy and knee flexion

<img src="../media/humanoid-knee.gif" width="760" alt="Side-by-side Blender pose sweep of the 2.1 m humanoid android. Left, Derived limit: 78.6 degrees knee flexion with 2.45 mm proxy overlap (within the 4.2 mm limit). Right, Sonnet appearance estimate #1: 130.0 degrees knee flexion with 100.75 mm proxy overlap.">

**Proxy definition and conventions.** [tools/humanoid.py](../tools/humanoid.py) (`SagittalLeg`) implements a 2D sagittal `(y, z)` six-pair collider check (`thigh-trunk`, `shin-trunk`, `foot-trunk`, `shin-thigh`, `thigh-shin`, `foot-thigh`) for the full-scale 2.1 m Enforcer model. Angles are **relative to the pictured stance** (module stance: hip `+7.8°`, knee `+20.4°`): positive hip swings the thigh forward (`+y`), and positive knee folds the shin backward toward the thigh.

**Pass criterion and tolerance.** A candidate box `(hip_min, hip_max) × (knee_min, knee_max)` must satisfy **two** requirements:
1. **Reach targets (`L3`):** contain the required crouch `(hip +17.2°, knee +29.6°)` and walking swing `(hip ±20°, knee 0°)` poses without exceeding the collision tolerance at those poses.
2. **Leg clearance (`L1`):** stay within **`TOL = 0.002 × L = 4.20 mm`** of maximum proxy penetration across a 5° grid including endpoints. Notice that `4.20 mm` is **accepted proxy penetration**, not positive surface clearance.

**Derived baseline and the −108° proxy artifact.** Replaying the pilot search (`SagittalLeg().derive()`) yields hip `[−65.0°, +50.0°]` and knee `[−108.0°, +78.6°]` with **2.45 mm** peak shin-thigh overlap (`≤ 4.20 mm`). The standalone script reproduces the original pilot evaluator across all **11,179** tested grid points to `1e-9`—which verifies **implementation parity**, not 3D physical validity. Because the purely geometric proxy models only interpenetration and includes no ligament or hard mechanical stop against hyperextension, the derived negative knee bound reaches **−108.0°**. That artifact illustrates a real limit of purely contact-based derivation: this sampled 2D contact check is not an anatomical or actuator limit.

**Video comparator.** The [humanoid clip](../media/humanoid-knee.mp4) compares the derived limit (`78.6°` flexion) against **Claude Sonnet appearance sample #1** (selected as the first sample, not cherry-picked as the worst). Both panels move from the rest pose to the pose compared, and both end at the crouch hip angle (`+17.2°`):
- At the shown pose `(17.2°, 78.6°)`: derived proxy overlap is **2.45 mm** (`shin-thigh`).
- At the shown pose `(17.2°, 130.0°)`: Sonnet #1 proxy overlap is **100.75 mm** (`shin-thigh`).
- Across Sonnet #1’s full declared box `([−45°, +100°], [−15°, +130°])`: worst-case proxy overlap reaches **145.57 mm** (`foot-trunk` at `(−45°, 130°)`).

---

## 3. Exploratory Claude 5.5 prediction check

On **2026-12-20**, we ran fresh, independent, **text-only** API calls (no images, no tools, no shared conversation state) across two models (`claude-sonnet-5-5`, `claude-opus-5-5`), two prompt conditions (`appearance` vs `brief`), and both robots (`android`, `dog`), with 3 samples per model (`n = 6` per cell, 24 scored answers total). Verbatim prompts are shipped in `docs/robots/`:
- Humanoid: [android_appearance.txt](robots/android_appearance.txt) · [android_brief.txt](robots/android_brief.txt)
- Robot dog: [dog_appearance.txt](robots/dog_appearance.txt) · [dog_brief.txt](robots/dog_brief.txt)

All 24 parsed answers live in [docs/robots/predictions.json](robots/predictions.json) and are scored offline by [tools/robot_checks.py](../tools/robot_checks.py) into [docs/robots/checks.csv](robots/checks.csv). Both prompt conditions ask for masses, joint ranges, and PD gains, but **this check scores joint-limit geometry only** (reachability + single-leg clearance, plus paired-foot clearance on the dog). Because reachability (`L3` / crouch+swing) is required, a trivial over-conservative guess such as `[0°, 0°]` **fails**.

| Robot | Condition | Passes | Exact 95% CI | Breakdown (Sonnet / Opus) | Worst overlap or min foot gap across cell |
|---|---|---:|---:|---|---|
| Humanoid (`android`) | Appearance (text only) | **0 / 6** | 0–46% | 0/3 · 0/3 | 82.6–145.6 mm peak overlap (tol 4.2 mm) |
| Humanoid (`android`) | Full brief (dims + targets) | **6 / 6** | 54–100% | 3/3 · 3/3 | 0.0–3.27 mm peak overlap (derived 2.45 mm) |
| Robot dog (`dog`) | Appearance (text only) | **0 / 6** | 0–46% | 0/3 · 0/3 | −80.7 mm paired foot gap (all 6 fail both clearance checks) |
| Robot dog (`dog`) | Full brief (dims + targets)* | **2 / 6** | 4–78% | 0/3 · 2/3 | Passing Opus #1: +15.8 mm, #2: +34.6 mm; 4 fails at −80.7 mm |

\* The dog full-brief group required six retries, bringing the total to 30 calls.

### Token-cap retry accounting

All initial calls used `max_tokens = 2000`. The 18 calls across `android_appearance`, `android_brief`, and `dog_appearance` completed with `end_turn` inside 2,000 tokens (598–1,838 total output tokens) and returned parseable JSON on attempt 1. **All 6 `dog_brief` calls exhausted `max_tokens = 2000` on internal thinking (`0/6` parseable JSON).** Those 6 exact prompts were retried mechanically at `max_tokens = 12000`, producing fresh samples that finished with `end_turn` in 2,245–5,750 output tokens (`2/6` passing). Full token metadata for all 30 calls (6 exhausted + 24 scored) is archived in [docs/robots/provenance.json](robots/provenance.json). Because the other 18 calls were not re-run at `max_tokens = 12000`, the `dog_brief` cell has a larger token cap than the other three cells.

---

## 4. Caveats

- **Small clustered samples (`n = 6` per cell).** Counts come from 3 repeats each of two models from one vendor family. Exact 95% Clopper-Pearson intervals are wide (`0/6`: 0–46%; `6/6`: 54–100%; `2/6`: 4–78%). Within `dog_brief`, `2/3 Opus vs 0/3 Sonnet` has a two-sided Fisher exact `p = 0.40` and is **not** evidence of a tier separation.
- **Text-only "appearance" condition.** Unlike the archived v2/v3b vision runs (where Gemini and Claude saw four renders), every prompt here is pure text; "appearance" means a prose description of how the robot looks, without images or measured dimensions.
- **Kinematic geometry only.** Neither the dog nor humanoid checks simulate dynamics, PD gains, actuator torque limits, contact friction, or walking gaits. The humanoid check is a 2D sagittal proxy and ignores lateral/3D motion; the dog bound covers spherical feet only, not shins, thighs, or torso collisions.
- **Not pooled with Rover.** The Rover suspension study holds each agent’s predicted masses fixed and swaps one subsystem at a time on a dynamic MuJoCo obstacle course. Do not combine Rover pass rates with the joint-limit counts above.

---

## 5. Reproduce

All commands run offline from the repository root with no API keys:

```sh
python tools/dog_motion.py --frames 7   # verify MuJoCo dog track endpoints (−80.63 mm vs +14.12 mm)
python tools/humanoid.py                # derive Enforcer limits and print proxy overlap
python tools/robot_checks.py            # re-score all 24 saved predictions and assert byte match with checks.csv
python tools/make_viewer.py             # rebuild the standalone 3-case offline showcase
python -m pytest tests/test_dog_motion.py tests/test_robots.py tests/test_viewer.py -q
```
