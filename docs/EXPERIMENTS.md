# Experiment record

[Overview](../README.md) · [W1–W9 campaign](STUDY_V4.md) · [Matched comparisons](COMPARISON.md) · [Validation](FOLLOWUP.md) · [Replay instructions](#reproduce)

These exploratory studies use one mesh per machine. We revised the tests after seeing results, including the v2 rover course and v3b aircraft drop. The sections below keep the versions separate. The original demo shows the earlier single-leg check. The [paired-leg test](FOLLOWUP.md#two-legs-moving-together) found a collision it missed.

## What was done

| Machine | Full size | MuJoCo proxy | Tests |
|---|---|---|---|
| Rover (6×6 truck) | 7 m | 6 wheels on sprung slide joints | rest, ledge drop, run over logs or bars |
| Fighter | 18 m | 3 oleo struts (spring + damper) | rest, 3.05 m/s drop with lift = weight, settle |
| Robot dog | 0.9 m | 4 legs, hip and knee hinges, PD hold | single-leg sweep with the other legs at rest, crouch and swing, hold its stance |
| Bomber (blind test) | 28 m | nose gear and two mains | rest, 3.05 m/s drop under the v3b lift model, settle |

- **One proxy, two kinds of numbers.** Both arms use the same geometry measured from the hero mesh, the same
  main-body centre-of-mass location and the same simulator settings. Only the parameter values differ.
- **Derived arm:** fixed rules, no model asked.
  - Spring k = static load ÷ droop, so the machine rests in its pictured pose.
  - Damping c = 2ζ√(km), with ζ the smallest value from 0.3 up that keeps the test impact inside the travel.
    After v1, the derived rule imposed a minimum ζ of 1.0 on the v2 fighter and the v3/v3b aircraft.
  - Dog joint limits: a contact sweep of the hero mesh on a 1° hip × knee grid. Each sweep moves one leg with
    its neighbors at rest. The four free boxes are intersected and shrunk by 2° (D-9).
- **Predicted arm:**
  - Gemini 4 Hydrogen: four pictures, 3 samples per cell.
  - GPT-6.3 Astra: a text description only, 3 samples.
  - Claude Opus 5.5: four pictures, 1 sample.

  Each call sees one machine, one size and one condition, and never the scoring code. Conditions:
  - **W (withheld):** overall length and joint layout only; the agent also declares its own travel and limits.
  - **plain:** plus the measured geometry (wheel positions, stroke, centre of mass).
  - **informed:** plus the requirements and the load cases with numbers. For the dog that includes the crouch and
    swing it must reach (D-8), so "informed" means "told the tests".
- **Two sizes.** Full size and 0.30 m, linked by Froude scaling: lengths scale with L, times and speeds with √L.
  The derived rules give the same verdicts at both sizes.
- **Numerical check.** Every test runs at time step dt and dt/2 and counts as passed only if it passes at both.
  - From v3 on, a test is *inconclusive* if its verdict flips between the two steps, or if its metric moves by more
    than 2% of its threshold, even when it fails at both. Inconclusive never counts as a pass.
  - In v1 and v2 a flip counted as a fail; the 2% rule was applied afterwards (D-10).
- **Local protocol records.** The team hashed rules, tests and prompts at each round. The recorded times
  come from local file metadata. The hashes support content checks but cannot independently establish timing.
  - v1, v3 and v3b were hashed before any answer was requested.
  - v2 (its tests, the withheld prompts and amendment A2) has one hash, made 81 s after the first withheld answer
    arrived, before any was scored.
  - Some files changed after hashing; each change is listed in DEVIATIONS or under "Checks" in RESULTS.

  See [RESULTS](RESULTS.md) (the full record), [PREREGISTRATION](PREREGISTRATION.md) and
  [DEVIATIONS](DEVIATIONS.md).

## Original results by test version

![Pass share by condition in each test version.](figures/main_result.png)

| Version | Status | Result |
|---|---|---|
| **v1** | prespecified | **The frozen tests as written could not answer the question:** on each machine, every parameter set failed one test, the derived one included. Under the ¾ dog crouch the code actually ran (D-7) the dog separated: derived 2/2, predictions 10/28. Totals: derived 2/6, predictions 10/84. |
| **v2** | repaired after the v1 results were seen (post-hoc) | Derived **6/6**, guessed (W) **5/42**. Exploratory, on the v1 answers: plain 18/42, informed 37/42 plus 1 inconclusive. |
| **v3** | blind, frozen before measurement | Halted before any prediction. Under the frozen drop test the derived arm was inconclusive in all 4 cells (it never settled within 3 τ at either time step), and almost no setting of a parameter grid could pass it. |
| **v3b** | one change to the drop test; post-hoc with respect to the v3 derived results, blind to every prediction | **Bomber:** W 1/14, plain 13/14 (+1 inconclusive), informed 10/14 (+4 inconclusive), derived 2/2. The helicopter passed 0 of 20 settings at each size in the existence gate and was dropped. The bomber's centre of mass was moved forward (V3-D1, below). |

### 1. A failure that came from the test

![Same fighter answer under two drop tests: v2 above, where it fails; v3b below, where it passes.](../media/fighter_artefact.gif)

In v2, 12 of 14 guessed fighter answers failed, all of them in the drop test. Lift equal to weight was held for
1.5 τ, so after the first bounce the airframe floated up and fell back hard when the lift was ramped off. The v3b
test cuts lift when the airframe root first stops descending after tyre contact. Under it **all 44 fighter answers pass**, up from 27 under v2.

![Strut travel of one fighter answer under the two lift models.](figures/lift_artefact.png)

### 2. The blind test: guessed travel overshoots the strut

![Bomber: declared travel and peak compression relative to the measured stroke.](figures/bomber_envelope.png)

On the one unseen machine that reached predictions, 13 of 14 guessed answers fail for a single reason: they declare
main-gear travel of 1.2 to 2.8 times the measured stroke. In their drops, peak compression above the pictured position
stayed below 56% of the measured stroke. The separation also rests on one measurement. Two careful readings of the main-gear stroke
differed by 2.7 times, and with the larger reading on each gear 10 of 14 guessed answers pass.

### 3. Joint limits: where the parts touch

![Hip × knee contact maps of the robot dog with the derived and one guessed range.](figures/dog_contact.png)

All 14 guessed dog answers fail the contact check: somewhere inside their declared limits the hero mesh's parts
collide.
- In 13 of them a leg enters the body or another leg, whichever width of knee seam ring is used.
- The 14th fails only on thigh–shin contact at the knee seam. It passes with the wider ring (0.060).
- Plain answers, given the measured geometry but neither a contact map nor the requirement, also failed it, 14 of
  14. Informed answers, told the crouch and swing the dog must reach, passed 11 of 14; their 3 failures are at the
  knee seam only.
- The derived limits pass this one-leg test by construction. Moving two legs together exposes a
  [collision inside those limits](FOLLOWUP.md#two-legs-moving-together).
- This check was rebuilt after the dog answers were scored (D-6): the first version read hollow solids.

![Robot dog, 0.9 m, sweeping one rear leg through its declared joint limits while the others rest. Left: limits derived from the model, no overlap. Right: Gemini's guess from four pictures, up to 39.4 mm of overlap for this leg.](../media/dog.gif)

### 4. Scale

The direction of the size difference varies with the comparison. The blind bomber shows a difference in declared travel.
- **v2, guessed answers:** 4/21 passed at tabletop size and 1/21 at full size.
- **Bomber, all predicted answers:** 14/21 at tabletop size and 10/21 at full size. All 5 inconclusive answers are
  full size.
- **Bomber, guessed answers:** 0/7 at tabletop size and 1/7 at full size.
  - Tabletop guesses overshot the measured stroke more: median declared travel 2.8× the stroke, against 1.5× at
    full size.
  - With the larger stroke reading, full-size guesses pass 7/7 and tabletop guesses 3/7.

## What this shows, and what it does not

- **Geometric requirements (suggested).** These are requirements about how far a strut or a leg can move before
  something hits.
  - On the dog and the bomber, guessed envelopes broke the geometric check (14 of 14, 13 of 14). On the rover they
    rarely did (2 of 14), and on the fighter never (0 of 14).
  - Given the measured stroke, 23 of 28 plain and informed bomber answers pass, and the
    other 5 are inconclusive.
  - The dog shows its limit: plain answers, given the geometry but no contact map, still failed the contact check.
- **Not closeness to a real machine.** There is no real machine, so "better" means passing the functional tests,
  not being closer to true values.
- **Dynamics are mixed.** Under the revised lift model, nearly every aircraft answer passed the dynamic drop test. On the rover's run over bars, a post-hoc test, 10 of 14 guessed suspensions triggered the stop-strike criterion, including nine that exceeded nominal bump travel.
- **By construction.** The derivation reuses the measured stroke and the single-leg clearance map tested
  by the evaluator. Plain and informed answers receive the stroke. These checks cannot establish physical fidelity.

## Validation and limits of the comparison

The v2 and v3b scores below remain reproducible. The follow-up narrows their interpretation.

| Check | Result |
|---|---|
| Two legs move together | The dog’s derived limits allow **80.6 mm of overlap** between two foot spheres. A narrower range preserves the required poses and gives over **13 mm** (first bound: 8 mm) of clearance for those spheres at full size. |
| Refine the timestep | In the helicopter grid, **0, 13, then 15 of 20** settings pass at each size as the timestep pair gets finer. The original exclusion depended on resolution. |
| Supply measured inputs | On nine biped designs, the simulator-tuned rule wins two shove comparisons and ties seven against a model given measurements and requirements. It loses three static comparisons and ties six. A general advantage remains unresolved. |

![Two simultaneous dog leg poses with the closest foot spheres under the archived and proposed limits.](figures/foot_clearance.png)

[Methods, uncertainty and scope](FOLLOWUP.md) · [Original experiment record](RESULTS.md)

## Clips

- [`media/demo.mp4`](../media/demo.mp4): a 103-second walkthrough of the original tests. The dog sequence moves one
  leg at a time, as that check scores it. The counts are those of the original tests, before the paired-leg and timestep
  checks.
- [`media/fighter_lift_artefact.mp4`](../media/fighter_lift_artefact.mp4): one fighter answer under the two drop tests.
- The rover and fighter clips are MuJoCo proxy runs baked onto the hero models in Blender 5.0 (EEVEE). The dog clip moves
  a simplified hero model through the tested angles and is drawn with MuJoCo's own renderer. The rover and dog clips show
  the derived machine beside the median failing answer, not the worst.
- In the rover and fighter clips, the surroundings are photographed HDRIs, textures and props from Poly Haven (CC0),
  placed for the camera; they are set dressing only and play no part in the simulation. The demo illustrates the simulated motion.

## Reproduce

Tested with Python 3.12 on macOS. From the repository root:

```sh
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/rover_swaps.py         # compare individual parameter substitutions
python tools/joint_results.py       # recount the W4–W6 joint comparisons
python tools/foot_clearance.py      # find and verify the dog collision
python tools/refine.py              # repeat one helicopter drop at four resolutions
python tools/paired.py              # recount the biped results from a compact CSV
python tools/check_hashes.py        # verify the manifests and documented revisions
python -m pytest -q                 # quick checks
RUN_SLOW=1 python -m pytest -q      # also run simulation regressions
```

The full replay compares v2 and v3b against the shipped scores in a temporary copy. The refinement study
uses the same v3b rules. Both leave `study/` untouched and require no API keys.

```sh
python tools/rescore.py             # 132 v2 + 46 v3b answers, exact comparison
python tools/refine.py --all        # 46 v3b answers + 40 helicopter grid settings
python tools/rover_swaps.py --rerun # replay the exploratory rover substitutions
```

**Not reproducible from this repository:**
- The hero meshes and the design pictures are not included, so the geometry measurement and the dog's contact sweep
  cannot be rerun from scratch. Before publication, the local folder path was removed from 30 archived
  picture prompts, which are checked against new hashes ([DEVIATIONS](DEVIATIONS.md)). Replay uses saved answers and never reads these paths.
- Their outputs ship (`study/measure/geom.json`, `study/v3/measure/geom_v3.json`, `study/results/dog_contact*.npz`),
  so the v2 and v3b scoring runs without the original assets. Re-rendering the clips requires additional assets.
- The biped studies include [joint results](joint_results.csv) and [shove outcomes](bipeds.csv) for recounting. So do the
  changed rover courses, the blind helicopter test and the found-model pilots ([STUDY_V4](STUDY_V4.md)). The simulation
  pipelines and raw model calls of all these later studies are outside this release.

## Repository layout

```
study/              the code and data as run, minus a local path in 30 prompts (layout kept so paths resolve)
  prereg*.json      local protocol records; FROZEN*.sha256 = original hash manifests
  predict/          prompts (cells/, cells_w/) and raw answers (raw/)
  results/          scores, tables, attribution and mass checks
  v3/               the blind test: aircraft proxy, v3b drop test, prompts, answers, scores
  clips/            trajectory export, Blender set and render, composition
docs/               RESULTS, DEVIATIONS, PREREGISTRATION, figures, claims.json
media/              GIF loops and clips
tests/              pytest
tools/              hash check, rescoring, collision and timestep checks, biped recount, figures
```

## Limits

- **Case studies.** One mesh per machine, not a population. Rigid bodies with linear springs and dampers; no tyre
  compliance or oleo orifice model.
- **Small samples.** Answers from one model in one cell are not independent. Counts are reported with denominators
  and no significance tests.
- **Different inputs.** GPT saw a text description; the other models saw pictures.
- **Moved centre of mass (V3-D1).** At uniform density the bomber's centre of mass fell behind its main wheels. Its
  results use a centre of mass moved forward, so the static load calculation assigns approximately 10% of the sprung
  weight to the nose gear.
- **Tests revised.** The v2 tests and the v3b drop test were written after earlier results were seen. The
  prespecified v3 analysis has no machine left after the v3b gate.

## How this was built

The AI coding agents used and what each one wrote are listed in the [README](../README.md#credits). The predicted arm uses
Gemini, GPT and Claude models as the subjects of the study. Results were checked by fresh-context Claude agents that
recomputed the tables from the score files; that is an internal check, not peer review.

## Licence

Code: MIT ([LICENSE](../LICENSE)). The README, the text in `docs/`, the figures and the media: CC BY 4.0
([LICENSE-docs](../LICENSE-docs)).
