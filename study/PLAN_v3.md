# v3: blind test on unseen machines — plan ([P-2026-12-18-V3], PROVISIONAL)

Written 18 Dec 2026, about 13:45 EST, before any v3 machine is measured or any v3 answer is requested.

## Why

v1's frozen tests could not separate the arms. v2 repaired the tests and the fighter damping rule after the first
answers were scored, so its numbers are exploratory. owl accepted the preliminary reading (18 Dec): *the result suggests
that geometric measurements and functional requirements substantially improve parameter selection.*

v3 tests that reading on machines the rules and tests have never seen. Everything is frozen first: the derivation
rules, tests, prompts, scoring and clip picks. Nothing is tuned afterwards. This is the step the external review
(Codex "review" session, 18 Dec) also asked for.

## Question (confirmatory)

On unseen machines, using the frozen v2 rules and tests:

- **H1:** do derived parameters pass more often than agent answers given only length and joints (condition W)?
- **H3:** does giving the agent the measured geometry (*plain*) raise its pass rate over W? Does adding the
  functional requirements and the load case (*informed*, v1 wording, no pass thresholds) raise it further?
- **H2 (secondary):** are tabletop (0.30 m) answers worse than full-size ones (the miniature hypothesis)?

## Machines

Two unseen aircraft from the PB2 batch, both tested with the unchanged F family:

| Machine | Gear | Notes |
|---|---|---|
| `heavy_bomber` | nose and two mains | The bombs falling below the open bay are not airframe. They are cut from the proxy and the clips by mesh island, before any measurement. |
| `helicopter` | two mains and a tail wheel | Trailing-arm gear. The proxy keeps the vertical slide strut at the wheel, as for the fighter. Both arms share this simplification. |

- **Optional third:** `rail_coach`. It needs a new rail course (a dipped joint and bumps), designed and frozen before
  its measurement. It is added only if owl wants a non-aircraft machine; the plan works without it.
- **Feasibility gate (parameter-free, frozen):** a machine is dropped before any answer is requested if a required
  measurement cannot be read from the mesh (wheel centre, radius, visible stroke, belly clearance). Dropping a
  machine is reported. Lesson from v1: no test may need a pose or load that the geometry itself forbids.

## What is frozen ([`prereg_v3.json`](prereg_v3.json) + `FROZEN_v3.sha256`, at the end of step 0, before any v3 measurement)

The prereg is the binding text; this section summarises it.

- **Derivation rules:** v2 unchanged. Bump travel is the visible stroke and droop is half of it. k = static load /
  droop, so the pictured pose is the static position. Damping is the stroke-limit ζ, then max(ζ, 1).
- **Tests:** v2, with fixes known before any v3 data:
  - F0 contact: bump ≤ stroke.
  - F1 rest.
  - F2 drop: no stop strike, and every tyre touches. Amendment A2 stays: the rise rule is dropped because it is
    infeasible while lift = weight.
  - F3 settle: within 3 τ after the lift is off.
  - **Sink speed:** 3.05 m/s at full size for every aircraft, Froude-scaled to tabletop by √(L_tab / L_full). The v1
    code scaled by √(L/18), which is right only for the 18 m fighter.
  - **Half-step rule (D-10, now implemented):** every test runs at dt and dt/2. A test passes only if it passes at
    both and its metric moves by no more than 2 % of its threshold. Otherwise it is *inconclusive* and counts as not
    passed. Inconclusive results are listed.
- **Conditions:**
  - **W:** pictures (or text), length and joints; the agent declares its own travel.
  - **plain:** adds the measured geometry.
  - **informed:** adds the requirements and the load case, in v1's wording (sink rate, lift = weight). No pass
    threshold is stated. This replicates the v2 condition owl's accepted headline rests on, so D-8 applies to it
    as before. *Changed at the freeze (13:45) from "words only": a words-only informed condition would not test
    the same claim.*
- **Arms and samples:**
  - Gemini Hydrogen: four design pictures, 3 samples per cell.
  - GPT astra: text description only, because the pictures are private; 3 samples per cell.
  - Opus 5.5: four pictures, 1 sample per cell.
  - Derived: no samples; the rules give one set.
- **Decision rules:**
  - **H1 supported** if derived passes ≥ 3 of its 4 cells and W passes < 50 % of answers.
  - **H3 supported** if pass rates rise W < plain < informed, with at least a 15-point step each, over 28 answers
    per condition (2 machines × 2 sizes × 7 answers).
  - Anything else is reported as not supported. No test, rule or threshold changes after the freeze (step 0).
- **Clip picks:** the tabletop rule, counting only failures that hold at both time steps.

## Steps and schedule (EST)

| # | Step | Who | Agents | When |
|---|---|---|---|---|
| 0 | Generalise the aircraft proxy (any gear list, tail wheel, per-machine belly geoms, sink speed per machine) and write the prompts and text descriptions. Freeze and hash. | Claude, main loop | 0 | Fri 18 Dec, 15:00–18:00 |
| 1 | Import and clean the meshes (drop the bombs), measure the gear (script plus hand-read crops, as D-1) and the centre of mass | Claude, main loop | 0 | Fri 18:00–21:00 |
| 1b | Independent read of the measurement crops | fresh Opus 5.5 | 1 | Fri 21:00 |
| 2 | Derived arm: compute and score | script | 0 | Fri 21:30 |
| 3 | Predictions: 2 machines × 2 sizes × 3 conditions = 12 cells | Gemini (agy), GPT (gateway), Opus | 36 Gemini runs in 4 sequential waves of 9, 36 gateway calls (about 150k of astra's free 1M/day), 12 Opus agents in 2 waves of 6 | Sat 19 Dec, 08:00–12:00, **after owl approves the agent count** |
| 4 | Score, tables, RESULTS v3 | script and Claude | 0 | Sat 12:00–15:00 |
| 4b | Fresh-context check of RESULTS v3 | Opus 5.5 | 1 | Sat 15:00 |
| 5 | Lab clips for the two aircraft (drop bay) | Blender | 0 | Sat evening |

The demo deadline is Sunday 20:00. The repo and figures are on Sunday ([REPO_PLAN.md](../REPO_PLAN.md)).

## Risks

- **Bomb removal or helicopter gear reading fails.** Then that machine is dropped at the gate, before any answer.
- **Two aircraft are one test family.** v3 says nothing new about legged or wheeled ground machines; the optional
  rail coach is the cheapest way to widen it.
- **Small samples.** 28 answers per condition gives coarse rates. The decision rules are written for effects the size
  of v2's (W 12 %, plain 43 %, informed 88 %), not for small ones.
