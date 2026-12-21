# Derived, not guessed

Can geometry and physics rules choose safer MuJoCo parameters than an AI agent’s prediction? Across three machines—a six-wheel rover, a quadruped dog and a 2.1 m humanoid—geometry-based rules help most when agents lack measurements or face coupled joint collisions.

<img src="media/rover-comparison.gif" alt="Two simulated 7 m rover runs over bars. The derived suspension stays within 92% of travel; a text-only GPT appearance estimate hits 104% and exceeds the nominal limit." width="840">

**Case 1 · Six-wheel rover.** The dashed line marks 100% of available travel. This text-only GPT appearance estimate reached 104% and exceeded the soft stop. [7‑second clip](media/rover-comparison.mp4) · [Data and method](docs/COMPARISON.md#reading-the-clip)

## Which suspension changes helped?

Keeping each prediction’s masses fixed and substituting derived parameters one step at a time raised rover passes from **3/14 to 14/14** on appearance-only estimates:

<img src="docs/figures/rover_replay.svg" width="610" alt="Rover passes out of 14: original predictions 3, plus travel limits 6, plus derived springs 11, plus matched dampers 14.">

Replacing only the dampers on measured travel gave just **5/14**. Given measured geometry alone, agents passed **9/14**; given geometry plus full task requirements, they already passed **14/14**. [All 42 answers](docs/rover_swaps.csv) · [Matched comparison](docs/COMPARISON.md)

## Joint limits: robot dog and humanoid

<p>
  <img src="media/dog-clearance.gif" width="49%" alt="0.9 m robot dog pose sweep. Single-leg hip limits allow 80.6 mm of same-side foot overlap; paired limits leave 14.1 mm of sampled clearance.">
  <img src="media/humanoid-knee.gif" width="49%" alt="2.1 m humanoid knee sweep. Derived 78.6 degree limit has 2.45 mm proxy overlap (within 4.2 mm tolerance); Sonnet appearance sample #1 bends to 130.0 degrees with 100.75 mm overlap.">
</p>

| Case | Guessed / single-leg baseline | Geometry-derived rule | Measured outcome |
|---|---|---|---|
| **Rover** (7 m, MuJoCo dynamics) | Appearance estimates: **3/14** pass | Measured travel + springs + dampers | **14/14** pass (appearance), **14/14** already on full brief |
| **Robot dog** (0.9 m, paired feet) | Single-leg hip `[−48°, +37°]` → **−80.6 mm** overlap | Paired hip `[−28°, +27°]` | **+14.1 mm** sampled gap (**>8.0 mm** proven bound) |
| **Humanoid** (2.1 m, 2D sagittal proxy) | Sonnet #1 knee `+130°` → **100.75 mm** pose overlap (**145.6 mm** box peak) | Derived knee `[−108°, +78.6°]` | **2.45 mm** peak overlap (`≤ 4.2 mm` tol; `−108°` is a proxy bound) |

**Exploratory text-only Claude 5.5 check (separate from Rover, `n = 6` per cell):**

| Robot (joint geometry only, no gait) | Appearance (text only) | Full brief (dimensions + targets) |
|---|---:|---:|
| **Humanoid** (`android`, 3 Sonnet + 3 Opus) | **0 / 6** | **6 / 6** |
| **Robot dog** (`dog`, 3 Sonnet + 3 Opus) | **0 / 6** | **2 / 6**\* |

\*All 6 `dog_brief` calls exhausted the initial 2,000-token cap (`0/6` parseable JSON) and were retried identically at 12,000 tokens. [Full robot study, prompts & caveats](docs/ROBOTS.md) · [Dog clip](media/dog-clearance.mp4) · [Humanoid clip](media/humanoid-knee.mp4)

## Validation and scope

- **Evaluator sensitivity.** Single-leg sweeps missed the dog’s paired-foot collision; refining the timestep moved helicopter passes from `0/20` to `15/20`; changing the aircraft lift-cutoff flipped fighter passes from `2/14` to `44/44`. [Validation checks](docs/FOLLOWUP.md) · [Experiment record](docs/EXPERIMENTS.md)
- **Scope.** Exploratory, unreviewed simulations on one mesh per machine. Rover replays cover one revised course (`v2`); dog and humanoid checks test kinematic geometry only (no gait or dynamics), and the humanoid uses a 2D sagittal proxy. Passing a test does not identify real hardware properties. [Original demo (1m43s)](media/demo.mp4) · [Biped results](docs/COMPARISON.md#joint-limits-and-controller-gains) · [Protocol changes](docs/DEVIATIONS.md)

## Reproduce

With Python 3.12 in a virtual environment, run from the repository root (no API keys required):

```sh
pip install -r requirements.txt
python tools/rover_swaps.py         # 42 matched rover replays
python tools/robot_checks.py        # re-score the 24 saved dog & humanoid predictions
python tools/make_viewer.py         # build offline 3-case HTML showcase
python -m pytest -q                 # fast test suite (set RUN_SLOW=1 for MuJoCo regressions)
```

Open `scratch/Derived-not-guessed.html` in a browser to explore the Rover, Robot dog, and Humanoid cases offline. [Full replay and archive layout](docs/EXPERIMENTS.md#reproduce) · [Frozen study hashes](tools/check_hashes.py)

Designed by 0vvI with Claude Code, Codex and Antigravity. [MIT code](LICENSE) · [CC BY 4.0 text, figures and media](LICENSE-docs)
