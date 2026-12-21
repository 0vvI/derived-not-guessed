# Derived, not guessed

**Can a robot pass a collision check and still hit itself?** A robot dog can. A humanoid shows what a collision check alone cannot tell us about a knee. A six-wheel rover lets us test how much measured geometry and task requirements help when choosing suspension settings.

[Robot dog](#robot-dog) · [Humanoid](#humanoid) · [Six-wheel rover](#six-wheel-rover) · [Offline demo](#reproduce)

## Robot dog

**Watch the front and rear feet on the same side.** On the left, each leg passes in isolation. Move both together and the foot spheres overlap by **80.6 mm**. On the right, the closest sampled pose leaves a **14.1 mm gap**.

<img src="media/dog-clearance.gif" width="840" alt="Two views of the 0.9 m robot dog. The highlighted foot circles nearly coincide on the left and stay apart on the right.">

Checking both legs together narrowed the hip range from −48°…+37° to −28°…+27°. The dog keeps the required crouch and swing but gives up 30° of hip motion. Even between samples, the same-side foot spheres stay **more than 8 mm apart** at full size. This guarantee covers only those spheres.

[Dog clip](media/dog-clearance.mp4) · [Correction to the original test](docs/ROBOTS.md#1-robot-dog-09-m-erratum-and-paired-leg-clearance) · [How the bound works](docs/FOLLOWUP.md#two-legs-moving-together)

## Humanoid

**Watch where the shin meets the thigh.** At the same hip angle, the derived knee limit of **78.6°** gives 2.45 mm of overlap in a simplified side view. The first Sonnet appearance estimate of **130°** gives 100.75 mm at the pose shown.

<img src="media/humanoid-knee.gif" width="840" alt="The 2.1 m humanoid bends its knee to the derived limit on the left and the predicted limit on the right. The right shin crosses into the thigh proxy.">

The 2D test allows up to 4.2 mm of overlap. It also allows the knee to extend to −108° because it lacks a mechanical stop. That angle illustrates why collision limits alone cannot specify a working joint.

[Humanoid clip](media/humanoid-knee.mp4) · [Knee angles and collision model](docs/ROBOTS.md#2-humanoid-21-m-enforcer-2d-sagittal-proxy-and-knee-flexion)

### Could a model choose joint limits from a description?

Both robot tests require the crouch and swing poses as well as collision checks. They evaluate **poses only**. Neither tests balance or walking.

| Passing predictions | Appearance described in text | Added dimensions and pose targets |
|---|---:|---:|
| Robot dog | 0/6 | 2/6 |
| Humanoid | 0/6 | 6/6 |

Each group contains three Sonnet and three Opus answers (Claude 5.5). All six detailed dog prompts exhausted the initial 2,000-token budget. Only that group was retried with a 12,000-token cap. These small exploratory samples support no model ranking. [Prompts, results and caveats](docs/ROBOTS.md)

## Six-wheel rover

**Watch the dashed line at 100% suspension travel.** The derived setup peaked at 92%. One text-only GPT estimate reached 104%, beyond the nominal soft stop.

<img src="media/rover-comparison.gif" width="840" alt="Two 7 m rover simulations crossing bars. The lower trace crosses the travel limit.">

The clip compares two complete setups. In a separate replay, we kept each prediction’s masses fixed and replaced suspension settings in stages. On the revised MuJoCo course, **3 of 14** appearance-based setups passed initially. **All 14** passed after the final change.

<img src="docs/figures/rover_replay.svg" width="610" alt="Passes out of 14. Original predictions 3, plus measured travel 6, plus derived springs 11, plus matched dampers 14.">

Order matters. With measured travel and the original springs, replacing only the dampers gave 5/14. Predictions given measured geometry already passed 9/14. With geometry and task requirements, they passed **14/14 before any changes**.

[Rover clip](media/rover-comparison.mp4) · [Matched comparisons](docs/COMPARISON.md) · [All 42 predictions and replays](docs/rover_swaps.csv)

## What the tests establish

Each example uses one design. The rover tests dynamics on one revised course. The robot sweeps check simplified geometry. Their pass counts answer different questions and should stay separate. These exploratory simulations cannot identify the real hardware settings.

The test itself matters. Finer timesteps resolved many inconclusive helicopter runs, and changing when lift ends changed the fighter verdicts. [Validation checks](docs/FOLLOWUP.md) · [Separate biped experiments](docs/COMPARISON.md#joint-limits-and-controller-gains) · [Experiment history](docs/EXPERIMENTS.md) · [Protocol changes](docs/DEVIATIONS.md) · [Original demo before the dog correction](media/demo.mp4)

## Reproduce

With Python 3.12 in a virtual environment, run from the repository root (no API keys required):

```sh
pip install -r requirements.txt
python tools/rover_swaps.py         # 42 matched rover replays
python tools/robot_checks.py        # re-score the 24 saved dog & humanoid predictions
python tools/make_viewer.py --start dog         # build offline 3-case HTML showcase
python -m pytest -q                 # fast test suite (set RUN_SLOW=1 for MuJoCo regressions)
```

Open `scratch/Derived-not-guessed.html` in a browser to explore the robot dog, humanoid and rover offline. [Full replay and archive layout](docs/EXPERIMENTS.md#reproduce) · [Frozen study hashes](tools/check_hashes.py)

Designed by 0vvI with Claude Code, Codex and Antigravity. [MIT code](LICENSE) · [CC BY 4.0 text, figures and media](LICENSE-docs)
