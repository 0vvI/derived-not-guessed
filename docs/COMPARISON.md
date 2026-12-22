# Where does derivation help?

[Project overview](../README.md) · [W1–W9 campaign](STUDY_V4.md) · [Rover data](rover_swaps.csv) · [Joint data](joint_results.csv) · [Robot joint limits](ROBOTS.md) · [Validation checks](FOLLOWUP.md)

> **Note:** The later dog and humanoid joint-limit comparisons and fresh 24-prediction Claude 5.5 text-only check use a different kinematic design and are documented separately in [ROBOTS.md](ROBOTS.md) (not pooled with the Rover matched-swap study below).

A mesh narrows the range of possible motion. A spring still needs a load and a target deflection. This study asks whether those inputs yield more functional settings than direct prediction under different levels of information. Success means passing a simulated task. The true internal properties of a real machine are unknown.

## Suspension on the six-wheel rover

![Passes as measured travel, derived springs and matching dampers replace the agent’s choices](figures/rover_swaps.png)

We replayed **every archived rover prediction**, including the successful ones. Each prediction kept its own total mass and wheel mass. We replaced the travel limits with the shared mesh-based range. On that range, we separately replaced the springs, the dampers, and both. The figure follows one sequence of replacements. The table includes the other branch.

| Inputs given to the agent | Original answer | Shared travel | Shared travel + springs | Shared travel + dampers | Shared travel + both |
|---|---:|---:|---:|---:|---:|
| Appearance, size and joint layout | 3/14 | 6/14 | 11/14 | 5/14 | **14/14** |
| Also measured geometry | 9/14 | 9/14 | 13/14 | 4/14 | **14/14** |
| Also task requirements | 14/14 | 14/14 | 14/14 | 13/14 | **14/14** |

**What changed.** In the first row, three more answers pass after replacing travel, five more after replacing spring stiffness and rest position, and three more after matching damping. Those increments depend on order. Replacing the damping coefficient while retaining the predicted springs can make things worse. Across all 42 answers that substitution loses eight passes and gains one relative to shared travel. The most informed predictions already meet the course requirements.

**How it works.** The [rover rule](../study/derive.py) estimates sprung mass by subtracting six wheel masses. It distributes the load across three axles using force and pitch-moment balance with a minimum-norm solution, then splits each axle load equally. Per wheel, the spring supports its load at the target droop. Damping uses the selected damping ratio and that spring’s supported mass.

```text
k = load / droop
springref = −droop
c = 2 ζ √(k × load / g)
```

For the 7 m reference rover the front wheel carries about 13.44 kN over 93.1 mm of droop. That gives 144.3 kN/m and 8.44 kN·s/m at the selected ζ of 0.30. This is a worked example under the assumed density and load split. In the [replay](../tools/rover_swaps.py), load, stiffness and damping scale with the ratio of the prediction’s sprung mass to the reference sprung mass. Scaling both stiffness and supported mass leaves natural frequency and the selected damping ratio unchanged. The damping-only column uses that same coefficient even when the agent chose a different spring.

**Scope.** This is a new exploratory analysis of the repaired v2 course after the original results were known. One design, two scales, seven answers per scale and condition (three Gemini image, three GPT text, one Claude image). The 42 answers yield 170 distinct configurations after removing duplicate inputs. Each runs at two timesteps. All original pass and failure codes matched the archive. The four tests check travel clearance, rest, ledge drop and running over bars. In the [CSV](rover_swaps.csv), R0 through R3 denote failed tests in that order. The original v2 course has no minimum achieved-speed test. The results provide no guarantee for faster runs, changed terrain or payloads.

### Reading the clip

The [seven-second clip](../media/rover-comparison.mp4) pairs two complete 7 m setups. The upper run is `derived__rover_truck__full__rule__s1`. The lower run is one selected failure, `gpt__rover_truck__full__withheld__s3`. The two setups can differ in mass. The matched replay above holds mass fixed within each prediction.

The [traces](rover_clip.csv) show the largest compression among six wheels as a percentage of each wheel’s own bump travel. They cover Blender frames 231–398 at 24 fps. The dashed line marks 100% travel. The simulator permits some compression past the nominal soft stop. The [scorer](../study/sim.py) flags a strike slightly earlier, within 2% of the combined bump and droop range.

The 92% and 104% labels use the full simulation window over the bars. They come from `dt.R3_logs.max_q_over_bump` in the [original scores](../study/results/scores_v2_rover_truck_stealth_fighter_robot_dog.json), rounded to whole percentages. The video samples can miss short peaks. The v2 verdict uses `v2_R3_logs`, which drops the original airborne-time requirement. Both runs failed that earlier requirement.

## Joint limits and controller gains

The biped experiments let us separate the effect of geometry from the effect of knowing the task. These are different mechanisms from the rover. W4, W5 and W6 are experiment IDs. Outcomes cover eligible cases C2–C8 across both sizes. C1 was a calibration case. A case counts if a reference setting other than D2 passed that task on the development schedule. This selection affects the denominator.

**W4 · Five qualifying designs out of nineteen.** A geometry-based range and static gains (D1) passed the geometric checks but failed the dynamic test in every eligible case. D2 kept those ranges and masses, then chose a gain multiplier by simulating the unloaded stance and crouch. The most direct comparison is against the two informed predictors, who had geometry and a nominal task brief but lacked the complete test distribution and measured masses and ranges.

| Method | Passes out of 64 eligible cases |
|---|---:|
| Appearance, size and layout, Gemini or GPT | 0 each |
| Geometry and nominal task brief, Gemini | 42 |
| Geometry and nominal task brief, GPT | 40 |
| Derived ranges and static gains, D1 | 0 |
| Fixed high-gain control, K10, added post hoc | 59 |
| Derived ranges and simulation-calibrated gains, D2 | **63** |

D2 beat the mean of the two informed predictors on all five designs, by **34.12 percentage points** on average when designs receive equal weight. The advantage over K10 is four cases on the loaded crouch hold. W4 supports the combined workflow. It cannot isolate a benefit of geometry alone or prove that simulation calibration is necessary.

**W5 and W6 · Give the predictor more information.** W5 reused the five designs and added one. W6 added three more. These are the recorded GPT text results only. W5 represents the GPT portion of a planned two-predictor comparison.

| Method or input | W5, six designs | W6, three designs |
|---|---:|---:|
| GPT with nominal brief, A | 48/78 | 28/40 |
| GPT also given test requirements and case families, R | 74/78 | 38/40 |
| GPT also given masses and joint ranges, E | 78/78 | 40/40 |
| D2 | 78/78 | 40/40 |

Most of the improvement comes when the requirements become explicit. In a separate rescore we replaced the masses and joint ranges in both A and E with shared values while retaining their respective gains. E’s average advantage over A fell from 39.01 to 2.58 percentage points in W5 and from 30.16 to 2.38 in W6. The later [shove comparison](FOLLOWUP.md#what-happens-with-comparable-inputs) remains unresolved. These results favor using measurements and task requirements explicitly. They do not establish a universal advantage over equally informed agents.

## Reproduce

After [installation](../README.md#reproduce), run from the repository root.

```sh
python tools/rover_swaps.py
python tools/rover_swaps.py --split model
python tools/rover_swaps.py --split size
python tools/rover_swaps.py --rerun --workers 4
python tools/plot_rover_swaps.py
python tools/joint_results.py
```

The rover replay requires no new agent calls. The [joint recount](../tools/joint_results.py) reads a compact CSV, with one row per design, size and case. A 1 denotes a pass, a 0 a non-pass, and an empty field an absent arm. The two common columns hold the shared-mass and shared-range rescores. The CSV retains ineligible cases with a flag. With access to the original run folders, `python tools/joint_results.py --source PATH_TO_RUNS` rebuilds it from the verdicts and feasibility reports. The biped models and prompts are outside this repository.
