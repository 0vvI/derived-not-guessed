# Derived, not guessed: results (18 Dec 2026, draft 3)

> **Historical results.** See the [later checks](FOLLOWUP.md) for the paired-leg counterexample, timestep sensitivity and biped comparison.
> "Pre-registered" in this file means fixed in a local file before the run. Nothing was filed with an outside registry.

Status: draft 3. The v2 part is a labelled deviation.

Reviewed by a fresh-context Opus 5.5 agent (08:00–08:20 EST); its confirmed findings are folded in below. A second
fresh-context Opus 5.5 check of draft 3's new claims (08:30–08:40) confirmed seven of nine and corrected the rest.

## In short

**Preliminary finding (exploratory; adopted as the working headline, 18 Dec):** the result suggests that geometric
measurements and functional requirements substantially improve parameter selection. Under the post-hoc v2 tests:

| Answers given | Pass |
|---|---:|
| length and joints only (W) | 5/42 |
| plus the measured geometry (plain) | 18/42 |
| plus the tests with their numbers (informed, D-8) | 37/42, plus 1 inconclusive |
| derived by rule | 6/6 |

The v2 tests were written after the answers were scored. The blind test on unseen machines
([PLAN_v3.md](../study/PLAN_v3.md)) is the confirmatory step.

**The blind test (v3, 18 Dec) qualifies this; see "v3" under Results.**
- **The fighter's gap depends on the lift model.** With lift removed at the end of the impact stroke (no float and
  second drop), all 44 fighter answers pass, length-and-joints-only ones included.
- **On the one unseen machine that reached predictions, the bomber,** answers given geometry pass 23 of 28, and guessed
  ones 1 of 14. All 13 failing guessed answers fail only because their declared travel exceeds the measured strut stroke.
  With the larger of the two readings on each gear (nose 0.015, main 0.016), 10 of 14 would pass.
- **Scope:** the evidence for the headline is strongest where the test is geometric (rover clearance, dog contact,
  strut stroke), not in the aircraft dynamics.

1. **The frozen tests cannot answer the question.** On each machine, every parameter set tested, the derived one
   included, failed one frozen test:
   - **Rover R3:** under the frozen droop rule (half the bump travel) the wheels cannot follow the logs. Withheld
     answers chose their own droop and failed too, mostly on stop strikes.
   - **Fighter F2:** fails under lift = weight.
   - **Dog D2 as written:** cannot be passed, because the hero dog's thigh meets its shin before the hips are that
     low.
2. **The dog separates under the crouch the code ran, a ¾ crouch.** It was fixed before the first prediction and
   was not listed until the review (D-7). Under it, derived passes 2/2 and predictions 10/28.
   - The difference comes from the contact test D1, which the derived arm passes by construction.
   - D1 was rebuilt after every dog answer had been scored (D-6).
3. **Tests repaired after the v1 results were seen (v2)** pass the derived numbers 6/6. Answers given only the
   overall length and the joints pass 5/42. The post-hoc risks are listed under H1.
4. **The "informed" prompts stated the test load cases with numbers** (D-8). Agents given the measured geometry and
   told the tests reach 37/42 under v2, plus one inconclusive answer. This is exploratory: those v2 tests were written
   after these answers were scored.
5. **Tabletop scale does not make the predictions worse.**

## Question

On the same proxy machine, do joint and suspension numbers derived from contact and load constraints on the hero
mesh pass fixed functional tests more often than numbers an AI agent predicts from the machine's appearance? And do
they keep passing at 30 cm tabletop scale?

- **H1:** the derived arm passes more often.
- **H2:** the predicted arm degrades at tabletop scale.
- **H3 (exploratory):** a prompt that states the requirements narrows the gap.

## What ran

- **Machines:** three hero meshes, each at full size and at 0.30 m.

  | Machine | Full size | Proxy |
  |---|---|---|
  | Rover | 7.0 m | 6 wheels on sprung slide joints |
  | Fighter | 18 m | 3 oleo struts |
  | Robot dog | 0.9 m | 4 legs, hip and knee hinges, PD hold |

- **Simulator:** MuJoCo 4.2.0, implicitfast. Every test runs at dt and dt/2; a test counts only if it passes at both.
  - One test flipped between the time steps: F3 for one Gemini withheld fighter answer, which fails F2 at both. It
    counts as a fail.
  - The pre-registered "metric moves more than 2% of its threshold" rule was not implemented (D-10).
- **Dog contact test (D1):** a geometric check on the hero mesh, independent of the time step.
- **Derived arm:** the rules in `study/prereg.json`, frozen before any prediction was requested.
  - `study/prereg.json` was saved at 06:44 EST and hashed at 06:51; the first prediction arrived at 06:52.
  - Its own "written" field says 07:25, and `study/PLAN.md` says 07:10 (file time 06:43). Both stated times are wrong; the
    file times are what count.
  - In v2, the fighter damping rule changes (below).
- **Predicted arms:**

  | Predictor | Input | Samples per cell |
  |---|---|---|
  | Gemini (`gemini-4-hydrogen-high`, its command-line tool) | four design pictures | 3 |
  | GPT (`gpt-6.3-astra`, gateway) | a text description only | 3 |
  | Opus 5.5, fresh agents | four pictures | 1 |

  - **v1 conditions:** *plain* (measured geometry given) and *informed* (geometry plus the test requirements), at two
    sizes: 84 answers.
  - **v2 condition W (withheld):** pictures or text, length and joints only. The agent also declares its own travel
    or limits: 42 answers.
- **All 126 answers parsed.** Three Opus answers were each missing one closing brace and were repaired without
  changing content (D-11).
- **Picture answers:** every one reports a "seen:" line with four colour words, one per picture. Three Gemini
  answers put progress notes before it. Some Gemini agents ran their own calculations in the read-only sandbox.

## Results

### v1, frozen tests (primary as pre-registered; dog D2 as run, D-7)

| arm | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| derived | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 2/6 |
| Gemini, plain | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/18 |
| Gemini, informed | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 2/3 | 3/18 |
| GPT, plain | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/18 |
| GPT, informed | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 3/3 | 5/18 |
| Opus, plain | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/6 |
| Opus, informed | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 2/6 |
| all predictions | 0/14 | 0/14 | 0/14 | 0/14 | 4/14 | 6/14 | 10/84 |

On each machine, every parameter set tested failed one frozen test:

- **Rover R3 (airborne share < 10% over the logs):** every parameter set failed, the derived one included,
  including the withheld answers that chose their own droop.
  - The frozen rule fixes the droop at half the bump travel; that is a rule choice, not a measured length.
  - With that droop the wheels cannot follow the logs.
  - One withheld answer that declared its own droop met the airborne limit (GPT tabletop s1, 0.088), but it struck
    its stops. So R3 is infeasible under the shared droop, not shown to be infeasible for every droop.
- **Fighter F2 (no contact loss after touchdown while lift = weight):** every parameter set failed, the heavily
  overdamped ones included. Once gravity is cancelled, a strut that returns to full extension carries no load.
- **Dog D2 as written in `study/prereg.json`:** lower the hip axes to the housing radius + 0.02 L, a lying-down pose.
  - That needs hip 30° and knee 117° on the front legs, and hip 55° and knee 118° on the rear legs.
  - On the hero mesh the thigh meets the shin there, 0.020 L deep: about seven times the effective threshold
    (0.003 L).
  - No box that contains this pose passes D1, and no box that leaves it out passes D2. Under D2 as written, every
    dog parameter set fails (derived 0/2, predictions 0/28).

**Under the ¾ crouch the code ran (D-7), the dog separates the arms.** The derived limits and gains passed at both
sizes; predictions passed 10/28 (plain 0/14, informed 10/14).

### v2, a labelled deviation (`study/prereg_v2.json`)

Timeline, from file times and the session record:

| When (EST) | What |
|---|---|
| 07:07 | the v1 scores were read |
| about 07:10 | v2 written |
| 07:13 | a correction: the first F0 limit text quoted clearances that no script had measured |
| 07:14:42 | the first condition-W answer arrived |
| 07:16:03 | amendment A2 hashed with v2, after the derived v2 fighter had failed v2's own F2 rule; no W answer had been scored |
| 07:17:55 | `study/score.py` edited after hashing, to skip note keys in the derived file (D-12); no test logic changed |

| Change | Before (v1) | After (v2) |
|---|---|---|
| Contact checks | none | **R0:** declared rover bump ≤ the tyre-to-body clearance measured per wheel. **F0:** declared fighter bump ≤ the visible piston stroke (D-1). |
| R3 | airborne share < 10% | stop strikes, pitch < 10° and reaching the end. The airborne share is reported. |
| F2 (A2) | no contact loss after touchdown | stop strike only. A2 also dropped v2's own first rule: the centre of mass may not rise after touchdown. |
| Derived fighter damping | ζ from the stroke limit | ζ = max(that value, 1) |
| Dog | | unchanged, so the ¾ crouch of D-7 applies here too |

Why A2 dropped the rise rule: with lift = weight, a strut that returns from compression without overshoot must be
slowed by tension. A ground contact cannot supply tension, so every linear strut leaves the ground. The rule as
written was passed by 0 of 44 fighter runs, and rebound is judged by F3.

**Primary v2 comparison: derived against condition W**

| arm | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| derived (v2 rule) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 6/6 |
| Gemini, withheld | 1/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 3/18 |
| GPT, withheld | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 | 2/18 |
| Opus, withheld | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/6 |
| all withheld | 1/7 | 2/7 | 0/7 | 2/7 | 0/7 | 0/7 | 5/42 (12%) |

Every passing run in this table stays within 2% of each threshold between dt and dt/2, so D-10 changes nothing here.

Sensitivity:

- **R0 and F0 limits raised by 25%:** 6/42 withheld answers pass.
- **Rover contact limit:** two withheld answers break it, both tabletop rovers.
  - Gemini s3 declares 1.03 times the clearance at the middle wheels and 1.08–1.09 at the rear.
  - Opus declares 1.13 and 1.19–1.20.
- **Dog knee seam ring raised to 0.060:**
  - withheld dog answers pass 1/14;
  - informed answers pass D1 14/14 and are functional 13/14;
  - plain answers pass 0/14.

  The derived knee range widens to −88°–87°, while the hip range stays −48°–37°.

**Exploratory: v2 tests on the v1 answers.** These tests were written after those answers' v1 scores were seen.

| | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| plain (geometry given) | 2/7 | 7/7 | 5/7 | 4/7 | 0/7 | 0/7 | 18/42 (43%) |
| informed (geometry + the tests, D-8) | 7/7 | 7/7 | 7/7 | 7/7 | 4/7 | 6/7 | 38/42 (90%) |

- Under the 2% half-step rule (D-10), one informed answer is inconclusive: Opus full-size fighter.
  - F3 settle is 0.44 τ at dt against 0.17 τ at dt/2, threshold 3 τ.
  - Its nose strut's peak travel over bump also moves, from 0.16 to 0.002.
  - Informed is then 37/42 plus 1 inconclusive.
- Pass rates per test, the pre-registered secondary outcome, are in `study/results/per_test.md`.

### Why withheld answers fail

From `study/results/attribution_v2.json`. Each run swaps one parameter group of a failing answer for the derived value,
scaled to the answer's own total mass, and reruns. The v1 swap analysis named in `study/prereg.json` was not run;
this v2 version replaces it.

- **Fighter (12 failing):**
  - The nose strut bottoms at 1.1–2.0× its declared travel. Nine also keep bouncing for 3.1–3.8 τ at the base
    time step (F3; one of them settles in time at half the step); three fail F2 only.
  - The agents declare 27–82% of the visible stroke and choose ζ 0.35–0.7. The two passing answers have ζ 0.5 and
    0.7; the derived v2 rule uses 1.0.
  - Their nose load shares (12–20%) are close to the derived 19%, so a misread load split is not the cause.
  - Swapping in the derived damping alone fixes 6 of 12. No single swap fixes the other 6.
- **Rover (11 failing):**
  - Ten trigger the stop-strike criterion on the logs (R3); nine of them exceed their nominal bump travel. Nine declare a
    bump of 55–98% of the clearance; the tenth, Gemini tabletop s3, declares up to 109%. Their springs are softer per
    kilogram than the derived ones, except one rear axle (GPT full s3, 4% stiffer).
  - Single swaps fix: mass 9, springs 5, travel 3, damping 3. The mass swap fixes because it stiffens the springs
    relative to the load; it is not evidence of a wrong mass.
  - One (Opus tabletop) passes R3 but fails R0: its tyres would enter the body.
  - Gemini tabletop s3 fails both; it declares up to 109% of the clearance.
- **Dog (14 failing):** every withheld answer fails D1.
  - **Seam-robust failures (13 of 14):** at the wider knee ring (0.060), the box reaches cells where a leg enters
    the body or another leg, 0.01–0.06 L deep:
    - rear legs at hip angles below about −50°, with the feet swung forward (`study/dog.py`: hip + moves the foot toward the
      tail);
    - front legs at hip angles above about 56–60°, feet swung back, with the knee straightened past about −20° to
      −50°. The boundary runs diagonally: hip 59° at knee −50°, 64° at −40°, 70° at −27°, 74° at −20°.
  - **Seam-dependent failures:** at the 0.050 ring, most blocked cells (63%) are rear knees meeting the knee-cap rim
    when straightened past −12°. These contacts, together with front knees folded past 79°, decide only one answer:
    GPT tabletop s1, which has no blocked cell at 0.060.
  - **Swaps:** the derived limits alone fix 7 of 14. The other 7 also let the stance sag more than 3° (D3).

### Hypotheses

- **H1: supported only under tests repaired after the v1 results were seen.**
  - **Under the frozen tests it is not testable:** on each machine every tested parameter set failed one test.
  - **With the dog's ¾ crouch as run:** derived 2/2 against predictions 10/28 on the dog.
  - **Under the v2 tests:** derived passes on every machine at both sizes. Answers given only the overall length and the joints, from pictures or text, pass 5/42:
    rover 3/14, fighter 2/14, dog 0/14.
  - **Caution.** Each of these favours the derived arm or was chosen after results were seen:
    - **The fighter damping rule changed after the predicted arm was seen.** Under v1 the derived fighter failed F3
      (0/2, settle 4.5 τ), while all 14 informed fighter answers passed it. The v2 rule (ζ ≥ 1) was written after
      that.
    - **A2 came after the derived v2 fighter failed v2's first F2 rule,** and 81 s after the first W answer
      arrived, though before any was scored. No v2 hash exists from before the first W answer arrived.
    - **D-6 rebuilt the dog contact test after every dog answer was scored.** It included choices made after
      scoring: the knee ring 0.045 → 0.050 and the leg-band labelling rule. Among the 8 plain dog answers scored
      before D-6, D1 passes went from 4 to 0. The ring sensitivity above shows that the seam choice decides one withheld answer.
    - **The derived arm passes some tests by construction.** D1, because its limits are the free box. F0, because
      its bump is the stroke. R0, because its bump is the clearance less 0.05 r.
- **H2: not supported.** The predictions do not degrade at tabletop scale. Withheld answers pass 1/21 at full size and
  4/21 at 0.30 m. The derived rules give the same verdict at both sizes, by Froude scaling.
- **H3: consistent with these case studies, not shown by them.**
  - **The counts:** agents given the measured geometry and the tests pass 38/42 under v2 (37 plus 1 inconclusive).
    Plain answers pass 18/42 and withheld answers 5/42.
  - **Why this is weak evidence:**
    - the v2 tests were written after these answers were scored;
    - the informed prompts stated the test load cases with numbers (D-8);
    - condition W and informed differ in two things at once, geometry and requirements;
    - there is one mesh per machine.
  - **The pattern they point to:** what makes the numbers work is the measured travel and contact limits plus the
    stated load case.
    - Pictures against text made little difference without measurements: Gemini from pictures passed 3/18, GPT from
      text 2/18.
    - This fits the starting hypothesis that appearance does not tell the stiffness, the travel or the joint limits.
    - Fresh tests and more meshes would be needed to show it.

### Checks

- **Mass invariance** (`study/results/mass_check.json`, rerun after D-6): scaling the density guess of the derived arm by
  0.5 or 2 leaves every v2 verdict unchanged on all three machines at both sizes.
- **v1 reproducibility after the v2 code changes:**
  - 36 rover and fighter v1 runs had earlier scores (the 07:07 file lacks the 24 Gemini rover and fighter runs);
    all 36 match in every field.
  - All 60 match the final file.
- **Frozen-file hashes:** `study/prereg.json`, `study/PLAN.md` and `study/predict/make_prompts.py` match `study/FROZEN.sha256`.
  - `study/proxy_geom.py` changed: a clearance field for R0 only.
  - `study/measure/geom.json` changed: D-5 and D-6.
  - v2 files are hashed in `study/FROZEN_v2.sha256`; `study/score.py` no longer matches it (D-12).
- **Independent review:** a fresh-context Opus 5.5 agent recomputed every table cell from the score files and
  matched them all. It also reproduced the derived rover and fighter values and found no logic error in
  `study/dog_solid.py`. Its other findings are folded in as D-7 to D-13 and the corrections above.

### v3, blind test on unseen aircraft (`study/PLAN_v3.md`, `docs/DEVIATIONS.md`)

**What was frozen:**
- `study/prereg_v3.json`, hashed at 13:44 EST before any measurement: the v2 rules and tests unchanged, the sink speed
  per machine, the 2% half-step rule implemented, and decision rules H1/H3/H2.
- The new aircraft code reproduces all 44 v2 fighter verdicts.

**Machines and measurement:**
- The bomber (28 m) and helicopter (14 m) from PB2.
- **The bomber's uniform-density centre of mass lies 1.5 m behind its main wheels (V3-D1).** Its results use a
  centre of mass moved forward so the nose gear carries about 10% of the sprung weight, and are labelled as a deviation.
- **Two independent stroke readings differed by more than 20% on every gear, so the smaller was used:**
  - bomber nose 0.010 and main 0.006 mesh units (0.34 and 0.20 m);
  - helicopter main 0.005 and tail 0.009 (0.07 and 0.13 m).

**v3 halted before predictions (V3-F1):**
- The derived arm passed none of its 4 cells (all 4 inconclusive under the half-step rule).
- With lift held at weight for 1.5 τ, short-stroke airframes float after the first touchdown and fall back hard when
  the lift runs out.
- An existence grid (full size, dt only) passed 0 of 20 settings on the helicopter and 2 of 20 on the bomber.

**v3b** (`study/prereg_v3b.json`, hashed at 15:06, before any prediction): one change. Lift equals weight only until the
airframe first stops descending after touchdown, which is the effect of the certification reduced-mass drop.
- **Frozen existence gate:** the bomber passes 14 of 20 grid settings in each size.
- **The helicopter is dropped:** 0 of 20 settings pass conclusively. Many pass at both time steps, but their metrics
  move by more than 2% of the threshold.
- **Predictions:** bomber only, 42 answers.

**Bomber results under v3b (V3-D1 geometry; `study/v3/results/scores_v3b.json`):**

| Condition | Pass | Inconclusive | Fail |
|---|---:|---:|---:|
| length and joints only (W) | 1/14 | 0 | 13 (all on F0: declared travel 1.2–2.8 × the measured stroke) |
| plus measured geometry (plain) | 13/14 | 1 | 0 |
| plus the load case (informed) | 10/14 | 4 | 0 |
| derived by rule | 2/2 | 0 | 0 |

- **Inconclusive:** all five inconclusive answers pass at both time steps.
  - Four move the F2 metric by 0.020–0.023, against a tolerance of 0.0196.
  - One moves the F3 settle time by 0.18 τ, against 0.06 τ.
- **Decision rules (one machine, so H1 needs both derived cells, by analogy with V3-N2, which was written for the
  helicopter-alone case and is not hashed):**
  - **H1 supported:** derived 2/2, W 7%.
  - **H3 not supported:** W to plain rises 86 points (step met), but plain to informed falls 21 points (step not
    met), all through inconclusive results.
  - **H2 not supported:** the tabletop pass rate (14/21) is above the full-size rate (10/21).
- **Stroke sensitivity** (`study/v3/results/v3b_stroke_sensitivity.json`): with the larger reading of each stroke (nose
  0.015, main 0.016), 10 of 14 W answers pass. The bomber's separation rests on a strut stroke that two careful
  readers put 2.7 times apart.
- **Fighter under v3b** (information only; `study/v3/results/regress_fighter_b.json`): all 44 v2 fighter answers pass at
  both time steps (W 14/14). In v2 every guessed fighter failure came from the float-and-second-drop phase that v3b
  removes.

**Reading:**
- **The pre-registered analysis (bomber dropped, V3-D1 option 1) has no machine left after the v3b gate.** The
  derived helicopter cells are inconclusive under v3b.
- **Plain, informed and derived answers take the measured stroke as their travel, so they pass F0 by
  construction.** The bomber's gap measures whether guessed travel fits within the measured stroke.
- **Geometry helps decisively where the test is geometric:** declared travel against a measured stroke, and in v2 the
  rover's clearance and the dog's contact.
- **Aircraft dynamics:** once the lift artefact is gone, the drop test passes nearly every answer, guessed or not.
- **Caveats:** one machine, with a moved centre of mass, after two test revisions. v3b is post-hoc with respect to
  the v3 derived results, though blind to every prediction.

## Deviations from `study/prereg.json`

- **D-1:** the fighter's strut bump is the visible piston length, read by hand from `study/measure/fx_gear_crops.png` (not shipped) (nose
  0.020, main 0.030 mesh units). The automatic clearance caught the fork and the strut.
- **D-2:** full-size lengths come from the asset records: rover 7.0 m (prereg 7.85) and dog 0.9 m (prereg 0.98).
  Verdicts do not depend on size, by Froude scaling.
- **D-3:**
  - The R2 window ends where the first log is reached. The frozen course puts the logs inside the 4 τ window.
  - R2 heave is measured at the centre of mass, not at the body origin.
- **D-4:** the D2 crouch is checked as the (hip, knee) pair that lowers the hip axis with the foot kept below it.
  Knee flexion alone cannot keep the foot below.
- **D-5** (before any dog answer was scored): joint-housing exclusion radii set to the measured outer extent plus a
  0.005 seam ring (hip 0.080), and the voxel from 0.0015 to 0.0010.
- **D-6** (after all dog answers were scored, found while preparing the clips): the dog contact solids were hollow.
  - **The fault:** they were voxelised from the mesh vertices only, and at 1 mm the vertex shell has gaps, so the
    fill step never filled. Every part was a one- or two-voxel shell (deepest reading 0.0014–0.0024). The test
    therefore measured surface proximity, and a leg swung through the body read as free.
  - **The repair** (`study/dog_solid.py`):
    - sample every triangle at 0.5 mm;
    - close and fill the whole dog: 2.17 M shell voxels become 75.5 M filled;
    - label each filled voxel by its nearest labelled vertex;
    - read penetration in the static solid of each leg (body plus the other legs).
  - **Corrections made along the way:**
    - The surface reading is subtracted: the threshold is 0.002 L + one voxel, because a surface sample reads one
      voxel (the rest pose reads exactly that).
    - The knee ring is 0.050, as its own rule gives (0.045 + 0.005); it had been set to 0.045.
    - In the leg band below the body's underside, material near the leg belongs to the leg. This keeps the knee cap's
      outer rim on the thigh.
  - **Effect:** derived limits hip −48°–37°, knee −10°–77°. Before D-6 they were −66°–118° and −88°–131°, from noise
    cells.
  - **Archive:** the pre-D-6 grids are kept as `study/results/dog_contact_D5.npz`. The pre-D-6 dog verdicts are void.
  - **Remaining biases,** all lenient and shared by both arms:
    - the effective threshold is 0.002–0.003 L;
    - the static depth field treats a leg's own rest volume as empty;
    - a shin entering its own hip housing counts as penetration.
- **D-7 (found by the review): D2 is a ¾ crouch, not the frozen lying-down pose.**
  - `study/prereg.json` asks for the hip axis lowered to the housing radius + 0.02 L.
  - The code (`study/dog.py` `crouch_pose`, frac 0.75) and the informed prompts used ¾ of the standing hip height. The
    ¾ value was set in `study/predict/make_prompts.py`, hashed at 06:51, before the first prediction.
  - Under D2 as written, every dog parameter set fails (above).
- **D-8 (found by the review): the informed prompts state test numbers.** `study/prereg.json` says the informed variant
  gives "no formulas and no thresholds". The prompts gave:
  - the rover's ledge height and speed and the log height;
  - the fighter's sink speed and lift = weight;
  - the dog's ¾ crouch and ±20° swing.

  So "informed" means "told the tests".
- **D-9: how the four legs' free boxes combine into one shared range.** `study/prereg.json` says "per leg" and does not
  say how.
  - The code intersects each leg's own largest box: hip −48°–37°.
  - The largest box on the combined grid would give hip −48°–76° with the same knee range.
  - No answer's verdict depends on it: every answer is checked against each leg's own grid.
- **D-10: the half-step "metric moves more than 2% of its threshold" rule was not implemented;** only pass/fail flips
  were checked.
  - Checked afterwards: every passing derived and withheld run is within 2%.
  - One exploratory informed answer is inconclusive (above).
- **D-11: answers with a missing closing brace were repaired rather than retried once.** Three Opus answers were
  affected, and their content is unchanged.
- **D-12: `study/score.py` was edited at 07:17:55, after the v2 hash.** The edit skips note keys (names starting "_") in
  the derived file. No test logic changed.
- **D-13: smaller implementation points.**
  - F3 reads heave at the body origin and the pitch speed as pitch rate × L/2.
  - The derived tabletop dog's static torques are 37% (hip) and 9% (knee) above the Froude-scaled full-size values,
    because a fixed position gain is used. Both sizes pass D3.
  - Neither changes a verdict.
- **v2:** condition W, R0/F0, the new R3 and F2, amendment A2 and the derived fighter ζ ≥ 1, as above.

## Limits

- **Proxies:** rigid bodies and linear springs and dampers, with no tyre compliance and no oleo orifice asymmetry.
  - Dog self-contact is checked on the hero mesh, not in MuJoCo.
  - The fused hero mesh has seams at the joints. The housing rings exclude them, and the knee ring's effect is
    reported above.
  - One hero mesh per machine, so these are case studies, not a population.
- **Small, correlated samples:** samples from one model in one cell are not independent. Treat the shares as
  descriptive; no p-values are given.
- **Inputs differ between models:** GPT saw text and the others saw pictures, so GPT's input differs. The pictures are Gemini's own design images.
- **The derived arm uses measurements the agents never had in condition W.** That is the point of the comparison,
  not a flaw. A fair reading: the measurement and the stated load case are what make the numbers work.

## Clips (cinematic part)

- **How they're made:** the hero meshes are cut into the MuJoCo bodies by rigid skinning (`study/clips/labels.py`,
  `study/clips/blend_render.py`), keyed from the tabletop trajectories (`study/clips/traj.py`, `study/clips/traj_dog.py`), and composed
  side by side (`study/clips/compose.py`) (rendered frames and clips are not in this repository; see `media/`).
- **Pairs:** each clip shows the derived machine beside one failing withheld answer.
  - Rover and fighter: the answer with the most common failure set whose key measure sits nearest the median.
  - Dog: the answer whose deepest seam-robust contact is the median of the 13 seam-robust failures (GPT tabletop
    s3, 0.038 L).
    - It is also a tabletop answer.
    - Ranked by blocked-cell count, the median would be Gemini tabletop s2.
- **Red rings mark:**
  - rover and fighter: stop strikes;
  - dog: only contacts that hold at both knee rings (0.050 and 0.060), on the camera-side leg, with the measured
    depth.

  | Machine | Failing answer shown | Its failure |
  |---|---|---|
  | Rover | GPT s3 | bottoms out on the logs |
  | Fighter | Gemini s1 | nose strut strikes, keeps bouncing |
  | Dog | GPT s3 | bench sweep. Rear feet swung forward to −55° touch the body (0.010 L). Front feet swung back to 65° with a straightened knee enter the belly (0.038 L). |

### Lab clips, full size

- **What they are:** the full-size runs (fighter 18 m, rover 7 m, dog 0.9 m) in a factory test hall, in real time
  (`study/clips/lab_set.py`, `study/clips/render_lab.sh`, `python study/clips/compose.py MACHINE --lab` (rendered frames and clips are not in this repository; see `media/`)). Same
  proxy, same tests, same scores as the tables above; only the set and the size differ from the tabletop clips.
- **What the set keeps from the simulation:**
  - **Fighter:** the hall floor is the ground plane, and the force plates are flush with it.
    - The lift (= weight, then ramped to zero, applied at the airframe's centre of mass) is drawn as a
      constant-tension cable. It runs through a slot in the spine to a fitting at the centre of mass, so it adds no
      pitching moment the simulation lacks, and it stays within about 0.3° of vertical.
    - At zero lift the cable is released and reeled in.
    - A 0.5 s pre-roll before t = 0 extends the test's own starting state backwards at constant speed: struts at full
      droop, 3.05 m/s sink, lift = weight, so no net force.
  - **Rover:** the platform is a concrete deck; the five half-buried logs are half-round bump bars of the same radius
    (0.03 L) and position.
  - **Dog:** the stand top is the lifted torso support.
- **Failing answers shown:** picked by the tabletop rules, applied to the full-size answers alone.
  - **Rule:** count only failures that hold at both dt and dt/2.
  - **Fighter:** GPT s2. It is in the most common failure set, {F2, F3}, with its nose strut at 1.65 × its travel,
    nearest the median of 1.60.
    - All three struts bottom out as the lift comes off.
    - It pitches up to 19° nose-up and is still bouncing 4.6 s later.
    - Gemini s2 sits exactly on the median, but its F3 failure does not hold at dt/2.
  - **Rover:** GPT s3, tied nearest the median. The front axle bottoms out on the bars.
  - **Dog:** Gemini s2, with the median seam-robust depth. Along the swept border its legs enter the body up to
    0.044 L.
- **What the fighter clip shows that the tabletop one hid at 4× slow:** both aircraft rebound off their springs
  while lift = weight is held after touchdown (centre-of-mass rise after first contact: derived 0.8 m, GPT s2
  2.6 m; `com_rise_over_L` × 18 m). The stop strikes come on the
  way back down, as the lift is taken off, not at first contact.
- **Check:** a fresh-context Opus 5.5 agent compared the set with the simulation and the captions with the scores.
  - **Found and fixed before the final render** (earlier frames are kept in `study/clips/frames_lab_stale/` (not shipped)):
    - the cable hung from a hook 3 m above the centre of mass, missing it by up to 1.2 m as the airframe pitched;
    - the pre-roll copied a frame recorded after touchdown, with the struts already 4 cm compressed;
    - the rover deck's hazard face stood 10 mm proud of the simulated edge;
    - barrier posts, a light stand and a camera tripod stood on the bump bars;
    - the first fighter pick's F3 failure does not hold at dt/2.
  - **Kept, because they come from the simulation or the mesh, not the set:**
    - the tyres sink up to 4–7 cm into the force plates, the soft-contact penetration of the simulation at 18 m;
    - the dog's hero belly sits 9–20 mm below the stand top, because the mesh underside is lower than the proxy's;
    - the citation check found nothing.

## Files

- **Tables:** `study/results/tables.md`, `study/results/per_test.md`.
- **Scores:**
  - `study/results/scores_rover_truck_stealth_fighter_robot_dog.json` (v1);
  - `study/results/scores_v2_rover_truck_stealth_fighter_robot_dog.json` (v2, includes the v1 answers).
- **Other results:**
  - `study/results/attribution_v2.json`, `study/results/mass_check.json`;
  - `study/results/dog_limits.json`, `study/results/dog_contact.npz` (D-6) and `*_ring060.*` (sensitivity);
  - `study/results/derived_all.json`, `study/results/derived_all_v2.json`.
- **Raw answers:** `study/predict/raw/*.txt`.
- **Prompts:** `study/predict/cells/` (v1) and `study/predict/cells_w/` (v2).
