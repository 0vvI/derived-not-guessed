# When a passing simulation hides a failure

[Overview](../README.md) · [W1–W9 campaign](STUDY_V4.md) · [Robot joint limits](ROBOTS.md) · [Original results](RESULTS.md) · [Protocol history](PREREGISTRATION.md)

The [original study](../study) asks whether a fixed rule can choose useful physical parameters for generated machines. Its most useful result is a way to test the evaluator itself. Change which parts may move, the resolution of the solver, or the information available to the comparison method. Each change affects what we can conclude.

The first two checks below are **post hoc**. The biped comparison uses a separate protocol. None replaces the archived scores. Run commands from the repository root after [installing the dependencies](../README.md#reproduce).

## Two legs moving together

![Closest sampled poses inside two sets of joint limits](figures/foot_clearance.png)

The original D1 contact test swept each leg against the body and its resting neighbors. The derived hip range of −48° to +37° passes that test. Its four independent joint limits also admit a pose in which the two left feet nearly coincide.

```sh
python tools/foot_clearance.py --mjcf closest.xml
python tools/foot_clearance.py --size tabletop
python tools/plot_clearance.py
```

Load the exported XML in MuJoCo, select the **closest_sample** keyframe and keep the simulation paused. The command creates a new file and refuses to overwrite an existing one. The pose is a geometric counterexample. We make no claim that a particular gait will reach it.

| Full-size proxy | Front hip, knee | Rear hip, knee | Signed surface gap |
|---|---|---|---:|
| Archived range | +36.5°, −10° | −35.5°, −5.5° | −80.63 mm |
| Candidate hip range [−28°, +27°] | +27°, −10° | −28°, +6.5° | +14.12 mm |

**How the bound works.** [The script](../tools/foot_clearance.py) computes two-link forward kinematics for every hip and knee combination at 0.5° intervals. Each leg has 29,925 sampled poses in the original range. A nearest-neighbor search between two sets of centers avoids enumerating 895 million pose pairs per side. The script checks the closest sampled poses against the [MuJoCo model](../study/dog.py). The [regression test](../tests/test_followup.py) also reloads the exported keyframe and checks MuJoCo’s contact distance.

For a thigh of length *a* and shin of length *b*, rounding each angle to the nearest sample moves the foot center by at most

```text
(a + b) × δ + b × δ,    δ = 0.25° × π / 180°.
```

The first term bounds rotation about the hip, the second about the knee. Subtract the sum for both legs from the sampled minimum. The candidate retains **over 8.0 mm at full size** and **over 2.6 mm at 30 cm** for the two same-side pairs throughout the continuous joint ranges. Both ranges retain the required crouch and swing, with the knees still at −10° to +77°. This bound covers **only the spherical feet**. The controller, other links, true mesh surfaces and deformation are outside it.

**Separate mesh check.** A later exploratory sweep of the voxelized mesh paired the front and rear leg on each side at 5° intervals including endpoints. Combining it with D1 changes derived contact passes from **2/2 to 0/2**. Informed answers stay at **11/14**. The candidate came from that search. Two widths of 55° tied for widest among the tested ranges and only one retained the required crouch. Finer edge screening used a subset of the surface samples. [Per-answer outcomes](dog_pairs.csv) allow a recount. Regenerating them requires the original geometry. The 80.63 mm measurement above describes the proxy spheres alone.

## When the timestep changes the verdict

```sh
python tools/refine.py
python tools/refine.py --all --workers 4
```

[The replay](../tools/refine.py) applies the [unchanged v3b judge](../study/v3/air_b.py) to successive pairs of runs. It checks the coarsest verdict against the archive for every setting. The table gives **pass / inconclusive / fail** counts. Both sizes had identical helicopter grid counts.

| Group | dt and dt/2 | dt/2 and dt/4 | dt/4 and dt/8 |
|---|---:|---:|---:|
| Helicopter grid, per size | 0 / 18 / 2 | 13 / 3 / 4 | 15 / 1 / 4 |
| Derived helicopter, both sizes | 0 / 2 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| Bomber, measured geometry | 13 / 1 / 0 | 14 / 0 / 0 | 14 / 0 / 0 |
| Bomber, informed | 10 / 4 / 0 | 14 / 0 / 0 | 14 / 0 / 0 |
| Bomber, withheld | 1 / 0 / 13 | 1 / 0 / 13 | 1 / 0 / 13 |
| Derived bomber | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |

For the full-size derived helicopter, peak travel fraction falls from 0.7552 to 0.7280, 0.7144 and 0.7067. All four meet the 0.98 limit. The first change of 0.0272 exceeds the allowed 0.0196. That makes the first pair inconclusive. A claim of infeasibility would go beyond the evidence. The original gate still excluded the helicopter, so there are no matching helicopter predictions in v3b.

The bomber’s 13 withheld failures persist because they concern declared travel. A second reading of the stroke [changes the result](EXPERIMENTS.md#2-the-blind-test-guessed-travel-overshoots-the-strut) independently of timestep. Neither check measures agreement with real hardware.

## What happens with comparable inputs?

A separate follow-up on nine qualifying biped designs (W7) supplied a text model with measurements, including masses and joint ranges, the task limits and the ranges of test conditions. The exact loads were withheld. The comparison uses its answers as given. Both methods get a performance brief. Only the tuned rules run simulations during selection.

- **D2** picks a gain multiplier using nominal standing and crouching.
- **D3** searches a wider ladder and maximizes the worst margin across calibration cases including shoves. The D2–D3 difference mixes the search range, objectives and cases.
- **K10** is a fixed high-gain control.
- **E** is a single GPT text answer per design and size with the measured inputs. These labels belong to the biped study. D3 here denotes a tuning method, separate from the dog’s standing test.

| W7 outcome | Feasible cases across both sizes | D2 misses | D3 misses | K10 misses | E misses | D3 minus E, mean pass rate difference per design |
|---|---:|---:|---:|---:|---:|---:|
| Shoves | 70 | 4 | 2 | 4 | 6 | +6.94 pp |
| Static tasks | 126 | 2 | 8 | 15 | 0 | −6.35 pp |
| Combined, descriptive | 196 | 6 | 10 | 19 | 6 | −1.97 pp |

**The primary shove comparison is unresolved.** D3 wins on two designs and ties seven. With two nonzero pairs, the smallest possible one-sided exact signed-rank p-value is 0.25, attained here. Removing the deckhand reduces the mean lead to **1.56 percentage points**. That omission is a post-hoc influence check. The static losses fall on three designs. On the one additional design (W9), all four methods pass all 22 feasible cases. That ceiling leaves the methods indistinguishable on this example.

**Denominator and scope.** W7 repeats eleven scenarios at two sizes per design. Two slow-shove cases have no passing probe outside D2 and D3 and are excluded by the study rule. A case succeeds when every applicable test passes. The analysis averages paired differences within each design, then gives designs equal weight. The 196 cases are repeated measurements on nine designs. The set is selected for rig and geometry quality. Masses depend on a simplified leg and trunk model. These conclusions concern this simulator and this selection of characters.

```sh
python tools/paired.py
```

[The recount](../tools/paired.py) checks completeness and duplicates in [the compact archive](bipeds.csv). Each row holds a feasibility flag and four binary verdicts, with 1 meaning pass. It keeps the two excluded rows. The original run folders are separate. With those available, `python tools/paired.py --source PATH_TO_RUNS` writes the same CSV from each run’s `gpt_stage/eval/*/verdicts.csv` and `probe_sealed/*/probe_report.json`. This supports a recount only. The biped simulations and agent calls cannot be regenerated from this CSV.
