# Derived, not guessed

**Physical numbers for generated 3D machines: derive them from what each part must do, or let an AI agent guess
them from pictures?**

![Rover, 7 m, outdoors over half-round bars. Top: suspension derived from the hero mesh. Bottom: GPT's guess from a text description; it strikes its bump stops on the bars.](media/rover.gif)

*Rover, 7 m. Top: numbers derived from the hero mesh. Bottom: GPT's guess from a text description only; its front
suspension bottoms out on the bars. Repaired tests (v2, written after the first answers were scored). MuJoCo proxy,
motion baked onto the hero model.*

> **Status: a preliminary, exploratory research prototype.** It is a set of case studies with one generated mesh per
> machine and small, correlated samples, and it has not been peer-reviewed. Tests were revised after results were
> seen (v2, then v3b), and the dog's contact check was rebuilt after its answers were scored (D-6). Every change is
> recorded with its reason. Read the numbers with their version labels.

## The question

Pipelines that turn generated 3D models into simulation assets often ask a model to *predict* masses, springs,
dampers and joint limits from how the object looks. But a machine's look does not fix its stiffness. This study
*derives* each number from what the part has to do instead:

- a spring must hold the weight inside the visible travel;
- a damper must absorb a stated impact without hitting the stop, then stop the bounce;
- a joint limit is where the parts touch.

On the same simulation proxy, do derived numbers pass fixed functional tests more often than numbers an AI agent
predicts from the machine's appearance? And do they keep passing when the asset is a 30 cm tabletop miniature?

## What was done

| Machine | Full size | MuJoCo proxy | Tests |
|---|---|---|---|
| Rover (6×6 truck) | 7 m | 6 wheels on sprung slide joints | rest, ledge drop, run over logs or bars |
| Fighter | 18 m | 3 oleo struts (spring + damper) | rest, 3.05 m/s drop with lift = weight, settle |
| Robot dog | 0.9 m | 4 legs, hip and knee hinges, PD hold | no self-penetration inside its limits, crouch and swing, hold its stance |
| Bomber (blind test) | 28 m | nose gear and two mains | rest, 3.05 m/s drop under the v3b lift model, settle |

- **One proxy, two kinds of numbers.** Both arms use the same geometry measured from the hero mesh, the same centre
  of mass and the same simulator settings. Only the parameter values differ.
- **Derived arm:** fixed rules, no model asked.
  - Spring k = static load ÷ droop, so the machine rests in its pictured pose.
  - Damping c = 2ζ√(km), with ζ the smallest value from 0.3 up that keeps the test impact inside the travel. v2
    raised the fighter's to at least 1, after the v1 results.
  - Dog joint limits: a contact sweep of the hero mesh on a 1° hip × knee grid. Each leg's largest collision-free
    box is found; the four are intersected into one range and shrunk by 2° (D-9).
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
- **Pre-registration.** Rules, tests and prompts were SHA-256 hashed at each round. File times are authoritative.
  - v1, v3 and v3b were hashed before any answer was requested.
  - v2 (its tests, the withheld prompts and amendment A2) has one hash, made 81 s after the first withheld answer
    arrived, before any was scored.
  - Some files changed after hashing; each change is listed in DEVIATIONS or under "Checks" in RESULTS.

  See [RESULTS](docs/RESULTS.md) (the full record), [PREREGISTRATION](docs/PREREGISTRATION.md) and
  [DEVIATIONS](docs/DEVIATIONS.md).

## What was found

![Pass share by condition in each test version.](docs/figures/main_result.png)

| Version | Status | Result |
|---|---|---|
| **v1** | pre-registered | **The frozen tests as written could not answer the question:** on each machine, every parameter set failed one test, the derived one included. Under the ¾ dog crouch the code actually ran (D-7) the dog separated: derived 2/2, predictions 10/28. Totals: derived 2/6, predictions 10/84. |
| **v2** | repaired after the v1 results were seen (post-hoc) | Derived **6/6**, guessed (W) **5/42**. Exploratory, on the v1 answers: plain 18/42, informed 37/42 plus 1 inconclusive. |
| **v3** | blind, frozen before measurement | Halted before any prediction. Under the frozen drop test the derived arm was inconclusive in all 4 cells (it never settled within 3 τ at either time step), and almost no setting of a parameter grid could pass it. |
| **v3b** | one change to the drop test; post-hoc with respect to the v3 derived results, blind to every prediction | **Bomber:** W 1/14, plain 13/14 (+1 inconclusive), informed 10/14 (+4 inconclusive), derived 2/2. The helicopter passed 0 of 20 settings in the existence gate and was dropped. The bomber's centre of mass was moved forward (V3-D1, below). |

### 1. A failure that came from the test

![Same fighter answer under two drop tests: v2 above, where it fails; v3b below, where it passes.](media/fighter_artefact.gif)

In v2, 12 of 14 guessed fighter answers failed, all of them in the drop test. Lift equal to weight was held for
1.5 τ, so after the first bounce the airframe floated up and fell back hard when the lift was ramped off. The v3b
test removes the lift once the airframe stops descending, which is the effect of the reduced-mass certification
drop. Under it **all 44 fighter answers pass**, guessed ones included.

![Strut travel of one fighter answer under the two lift models.](docs/figures/lift_artefact.png)

### 2. The blind test: guessed travel overshoots the strut

![Bomber: declared travel and peak compression relative to the measured stroke.](docs/figures/bomber_envelope.png)

On the one unseen machine that reached predictions, 13 of 14 guessed answers fail for a single reason: they declare
more strut travel than the mesh shows, by 1.2 to 2.8 times. In the drop itself no guessed strut uses more than 56%
of the measured stroke. The separation also rests on one measurement. Two careful readings of the main-gear stroke
differed by 2.7 times, and with the larger reading on each gear 10 of 14 guessed answers pass.

### 3. Joint limits: where the parts touch

![Hip × knee contact maps of the robot dog with the derived and one guessed range.](docs/figures/dog_contact.png)

All 14 guessed dog answers fail the contact check: somewhere inside their declared limits the hero mesh's parts
collide.
- In 13 of them a leg enters the body or another leg, whichever width of knee seam ring is used.
- The 14th fails only on thigh–shin contact at the knee seam. It passes with the wider ring (0.060).
- Plain answers, given the measured geometry but neither a contact map nor the requirement, also failed it, 14 of
  14. Informed answers, told the crouch and swing the dog must reach, passed 11 of 14; their 3 failures are at the
  knee seam only.
- The derived limits are the free region itself, so they pass by construction.
- This check was rebuilt after the dog answers were scored (D-6): the first version read hollow solids.

![Robot dog, 0.9 m, sweeping its declared joint limits. Left: limits derived from the model; right: Gemini's guess from four pictures.](media/dog.gif)

### 4. Scale

Pass rates did not get worse at 30 cm, but the blind bomber shows a scale effect in the declared envelope.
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
  - Measuring the mesh fixes it: given the measured stroke, 23 of 28 plain and informed bomber answers pass, and the
    other 5 are inconclusive.
  - The dog shows its limit: plain answers, given the geometry but no contact map, still failed the contact check.
- **Not closeness to a real machine.** There is no real machine, so "better" means passing the functional tests,
  not being closer to true values.
- **Dynamics are mixed.** On the aircraft, once the drop test was fair, nearly every answer passed it, guessed or
  not. On the rover's log run, a post-hoc test, guessed suspensions bottomed out in 10 of 14 answers.
- **By construction.** The derived arm passes the contact checks, because its travel is the measured stroke or
  clearance and its limits are the free box. Plain and informed answers pass the stroke check the same way, because
  they were given the stroke.

## Clips

- [`media/demo.mp4`](media/demo.mp4): a 103-second walkthrough.
- [`media/fighter_lift_artefact.mp4`](media/fighter_lift_artefact.mp4): one fighter answer under the two drop tests.
- The clips are MuJoCo proxy runs baked onto the hero models in Blender 5.0 (EEVEE). The rover and dog clips show
  the derived machine beside the median failing answer, not the worst.
- The surroundings are photographed HDRIs, textures and props from Poly Haven (CC0), placed for the camera; they are
  set dressing only and play no part in the simulation. In a blind comparison with real photographs they still read
  as renders.

## Reproduce

Tested with Python 3.12 on macOS. From the repository root:

```sh
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/check_hashes.py        # frozen files against their pre-registered hashes
python -m pytest -q                 # tables, derived numbers and the README's key numbers (docs/claims.json)
```

To rerun every simulation and compare it with the shipped scores (about a minute on a laptop; it works in a
scratch copy and leaves `study/` untouched):

```sh
python tools/rescore.py             # v2: 132 answers, v3b: 46 answers; exits 1 on any difference
```

**Not reproducible from this repository:**
- The hero meshes and the design pictures are not included, so the geometry measurement and the dog's contact sweep
  cannot be rerun from scratch.
- Their outputs ship (`study/measure/geom.json`, `study/v3/measure/geom_v3.json`, `study/results/dog_contact*.npz`),
  and every step after measurement reruns from them.

## Repository layout

```
study/              the code and data exactly as run (layout kept so paths resolve)
  prereg*.json      pre-registrations; FROZEN*.sha256 = their hashes
  predict/          prompts (cells/, cells_w/) and raw answers (raw/)
  results/          scores, tables, attribution and mass checks
  v3/               the blind test: aircraft proxy, v3b drop test, prompts, answers, scores
  clips/            trajectory export, Blender set and render, composition
docs/               RESULTS, DEVIATIONS, PREREGISTRATION, figures, claims.json
media/              GIF loops and clips
tests/              pytest
tools/              hash check, rescoring, figure script
```

## Limits

- **Case studies.** One mesh per machine, not a population. Rigid bodies with linear springs and dampers; no tyre
  compliance or oleo orifice model.
- **Small samples.** Answers from one model in one cell are not independent. Counts are reported with denominators
  and no significance tests.
- **Different inputs.** GPT saw a text description; the other models saw pictures.
- **Moved centre of mass (V3-D1).** At uniform density the bomber's centre of mass fell behind its main wheels. Its
  results use a centre of mass moved forward so the nose gear carries 10% of the weight.
- **Tests revised.** The v2 tests and the v3b drop test were written after earlier results were seen. The
  pre-registered v3 analysis has no machine left after the v3b gate.

## How this was built

Designed and directed by 0vvI. The code was written with AI coding agents (Claude Code and Codex). The predicted arm
uses Gemini, GPT and Claude models as the subjects of the study. Results were checked by fresh-context Claude agents
that recomputed the tables from the score files; that is an internal check, not peer review.

## Licence

Code: MIT ([LICENSE](LICENSE)). This README, the text in `docs/`, the figures and the media: CC BY 4.0
([LICENSE-docs](LICENSE-docs)).
