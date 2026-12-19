# Derived, not guessed: physical numbers for generated machines

Prototype plan, written Fri 18 Dec 2026 07:10 EST. Deadline: Sunday 20 Dec, 20:00 EST.
Source: the planning session of 18 Dec 04:10–04:33 EST (owl's question, Claude's narrowed scope).
Decision log: `[P-2026-12-18-DP1]` in `~/projects/miniature/PENDING_DECISIONS.md` (PROVISIONAL).

## The question

**A machine's look does not fix its stiffness.** Agent pipelines that build simulation-ready assets (ARTISAN,
PhysX-Anything) let a model *predict* masses, springs, dampers and joint limits from appearance. We instead
*derive* each number from what the part must do:

- a spring must hold the weight inside the visible travel;
- a damper must stop the bounce and absorb a stated impact without hitting the stop;
- a joint limit is where the parts touch.

> **Research question.** On the same proxy machine, do numbers derived from contact and load constraints pass a
> fixed set of functional tests more often than numbers an agent predicts from pictures, and do they keep passing
> when the asset is used as a 30 cm tabletop miniature?

- **H1 (full size):** derived numbers pass more of the tests than predicted ones.
- **H2 (scale):** predicted numbers lose more passes at tabletop scale than at full size. Derived numbers pass
  equally at both, because every rule rescales with size.
- **H3 (exploratory):** telling the agent the requirements in words, with no formulas, narrows the gap.

**What this cannot show.** There is no real machine to weigh, so "better" means passing tests fixed in advance.
It does not mean closer to a true value. On familiar machines at real size the agents may do well, and the gap
may show only at miniature scale. Both outcomes are reported.

## Scope (frozen)

| Machine (hero build) | Mechanism under test | Derived from |
|---|---|---|
| Rover, 6×6 truck (`rover_truck__v2`) | 6 suspension springs and dampers, wheels rolling | weight, visible wheel-arch travel, ledge drop |
| Fighter (`stealth_fighter__v2`) | 3 landing-gear struts | static weight share per gear, strut stroke, certification drop test |
| Robot dog (`robot_dog__v2`) | 8 leg joints: hip and knee limits, holding gains | contact sweep on the hero mesh, standing load |

**Out of scope:** new models or credits; relighting fixes; train coupling; the helicopter and the other
machines; the viewer study; MeshGate repairs.

## Two arms, one proxy

Both arms use the same proxy for each machine: geometry measured from the hero mesh (wheel and gear positions,
radii, travel, pivots), the same centre of mass and the same simulator settings. Only the parameter values differ.

- **Derived arm.** The rules in `prereg.json` turn geometry, gravity and the stated test loads into numbers. No
  model is asked anything.
- **Predicted arm.** Each agent sees the machine's four pictures (or a text description), its size and the proxy's
  joints. It writes the numbers an MJCF author would: masses, stiffness, damping, spring reference and limits.
  Two prompt variants:
  - **plain:** prior pipelines' style;
  - **informed:** adds the functional requirements in words.

  Each agent answers separately at full size and at tabletop size. It never sees the other size or the tests.

| Predictor | Input | Samples per cell |
|---|---|---|
| Gemini (Hydrogen, `agy`) | four pictures plus text | 3 |
| GPT (`gpt-6.3-astra`, gateway) | text description only; the pictures are private | 3 |
| Claude Opus 5.5 (fresh agent) | four pictures plus text | 1 |

## Tests (thresholds frozen in `prereg.json` before any prediction is read)

Full size and tabletop size use Froude scaling. Lengths scale with L, times and speeds with √L, and the time step
and contact softness follow. A derived machine should therefore behave identically in dimensionless terms.

- **Rover course:** rest, a ledge drop of 0.05 L, then five half-buried logs at speed.
  - R1: at rest, every wheel sits between its stops.
  - R2: the ledge drop strikes no bump stop, and heave settles within the scaled time.
  - R3: over the logs, no stop strikes, every wheel is airborne less than 10% of the time, and pitch stays under 10°.
- **Fighter:**
  - F1: at rest, every strut sits between its stops.
  - F2: drop test at 3.05 m/s (10 ft/s), Froude-scaled, with lift equal to weight (the certification limit
    drop test). No strut bottoms out, and no wheel bounces off.
  - F3: the oscillation settles within the scaled time after lift is removed.
- **Robot dog:**
  - D1: no thigh–shin or leg–body penetration anywhere inside the declared limits. This is checked on the hero mesh.
  - D2: the declared limits include a collision-free lying-down pose and a ±20° walking swing.
  - D3: standing under gravity with the declared gains, no joint droops more than 3°.

Numerical soundness, required for any result to count: every test is repeated at half the time step. A result is
**inconclusive** if a pass/fail flips, or if a metric moves more than 2% of its threshold.

## Cinematic deliverable

One clip per machine in the miniature look, using the real hero model:
- a tabletop set, steep camera, shallow focus, the film's grade;
- the derived machine side by side with the most typical failing prediction, each labelled.

The hero mesh is a single fused shell. A builder cuts it into rigid parts with the geometric selectors in
`measure/parts.json`, then bakes the MuJoCo body poses onto those parts. Renders are checked frame by frame for
cracks at the cuts.

## Schedule (EST)

| When | Work | Done when |
|---|---|---|
| Fri 07:00–08:00 | This plan, `prereg.json` frozen (sha256 in the log), PROVISIONAL entry | hash recorded |
| Fri 08:00–10:00 | Geometry: wheels, gear and pivots measured, overlays checked by Claude; `parts.json` | overlays match the mesh |
| Fri 10:00 | Launch the predicted arm: Gemini, GPT and Opus run in the background | all predictions on disk |
| Fri 10:00–15:00 | `derive.py`, rover and fighter proxies, tests R and F, half-step checks | rover and fighter rows of the table |
| Fri 15:00–20:00 | Dog: part cut, contact sweep, derived limits, D tests | dog row |
| Sat 08:00–12:00 | Predicted arm scored, full table, failure gallery (MuJoCo renders) | `RESULTS.md` v1 |
| Sat 12:00–20:00 | Builder: cut hero meshes, bake, set, first clip (rover) | rover clip checked |
| Sun 08:00–15:00 | Fighter and dog clips, final renders | three clips |
| Sun 15:00–19:00 | README, fresh-context Opus 5.5 review, fixes | review passed |
| Sun 20:00 | Hand-off to owl | — |

**Hard stop rules.**
- If the clips slip, ship the table and the MuJoCo-rendered failure gallery. Clips come last.
- If the dog slips, ship two machines.
- A null or negative result is published as found.

## Files

`function_params/`
- `PLAN.md`, `prereg.json`
- `measure/`: geometry and part selectors
- `derive.py`: derived arm
- `proxies.py`: MJCF builders
- `tests.py`: tests and the half-step check
- `predict/`: prompts, raw answers and parsed JSON
- `results/`
- `RESULTS.md`
- `shots/`: Blender clips
