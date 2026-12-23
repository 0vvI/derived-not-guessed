# Derived, not guessed

**Two leg poses can each pass a collision test on their own and still collide when combined.** This project finds that
failure in robot simulation models, measures it, and checks repairs over whole ranges of motion instead of sampled poses.

<img src="media/paired-legs.gif" width="840" alt="Spot simulation model in three panels. Front leg alone: pass, 9 mm gap. Rear leg alone: pass, 3 mm gap. Both together: fail, 89 mm overlap, front foot inside rear thigh.">

[**Watch the 78-second method video**](media/method.mp4) · [Results](docs/QUADRUPEDS.md) · [Protocol, committed before the run](https://github.com/0vvI/derived-not-guessed/blob/e2965236e0fdce9713cb781987889a8317d15a84/docs/QUADRUPED_PROTOCOL.md) · [Results file](docs/quadrupeds.json) · [Checker](tools/quadruped_audit.py) · [Tests](tests/test_quadruped_audit.py)

## The finding

We first saw this on a generated 3D robot dog: every leg passed its own check, yet two feet could overlap by 81 mm. To
see whether that was a quirk of one mesh, we ran the same test on six public models of commercial and research robots.
All six contain the same failure.

| Public model (MuJoCo Menagerie) | Pairs that pass alone but collide together | Deepest overlap in the sample |
|---|---:|---:|
| Unitree A1 | 3.5% | 35 mm |
| Unitree Go1 | 3.8% | 43 mm |
| Unitree Go2 | 3.4% | 41 mm |
| Boston Dynamics Spot | 5.9% | 89 mm |
| Google Barkour v0 | 2.0% | 38 mm |
| Google Barkour vB | 3.5% | 36 mm |

Each row takes 20,000 random pairs of front and rear poses on the left side. Every pose had already passed alone. A
collision means more than 1 mm of overlap. A separate calculation, without MuJoCo's collision code, gave the same depth,
to 0.1 mm, at each model's deepest sampled pose.

This alone does not show a defect in the robots or their models, and we tested no controllers. The mistake is to conclude that two
poses are safe together because each one passed separately.

## The method

<img src="docs/figures/box_check.png" width="840" alt="A map of front and rear hip angles split into boxes. Large boxes are verified clear. Small boxes gather around the collision region.">

1. **Find it.** Pick poses that pass alone, then test them together.
2. **Check whole ranges.** Measure each gap at the centre of a box of poses. Subtract the most that both legs could close it
   inside that box. If every gap stays positive, the whole box is clear. If not, split it and repeat. The answer is
   verified, a counterexample, or undecided.
3. **Price the repair.** Shrink the joint limits until the whole range is verified, then report what was lost.

On the generated dog, narrowing the hips from 85° to 55° keeps the required crouch and swing and leaves more than 13 mm
between the same-side foot spheres at every pose in the range. On the public models, shrinking all four joints evenly
keeps under 1% of the original four-joint volume. That suggests checking the legs together rather than relying on tighter fixed
limits, though a smarter choice of limits may lose less.

## Try it

```sh
pip install -r requirements.txt            # Python 3.12
python tools/foot_clearance.py             # the generated dog, before and after the repair
python tools/quadruped_audit.py            # stored results for the six public models
```

To rerun the six-model audit from scratch (about a minute on a laptop):

```sh
git clone https://github.com/google-deepmind/mujoco_menagerie scratch/menagerie
git -C scratch/menagerie checkout c78175e250ba36b0c131b8886bdce64eb77bb22a
python tools/quadruped_audit.py --menagerie scratch/menagerie
```

## Other ways a test misled us

<img src="media/rover-comparison.gif" width="640" alt="Two suspension setups of a 7 m rover crossing bars. The lower one exceeds its travel limit.">

*The same rover with computed settings (top, 92% of its suspension travel used) and with one AI guess (bottom, 104%).*

The dog came out of a wider question: can an AI model guess the physical settings of a 3D machine, or should they be
computed from its geometry? The answers depended heavily on the test.

- **The load model.** Changing when lift was released in a landing test raised fighter-jet passes from 27 to 44 out of 44,
  with no change to the settings.
- **The timestep.** Each setting is run at two timesteps, and the two must agree. At each machine size, the coarsest pair
  passed 0 of 20 helicopter settings and left 18 undecided. The finest pair passed 15.
- **The information given.** In the rover study, 3 of 14 guesses from appearance passed. Guesses given the measurements and the
  requirements passed 14 of 14, the same as computed settings. On these tests we found no advantage for computing them.

[Rover study](docs/COMPARISON.md) · [Full research record, including null results](docs/PROGRAM.md)

## What you can check yourself

| Part | Inputs in this repository | What you can rerun |
|---|---|---|
| Six public quadrupeds | Code and results; models are a free download | Everything |
| Generated dog and rover | Measured geometry, saved AI answers, simulator | Simulation and scoring; not the original mesh measurements |
| Aircraft | Measured geometry, saved AI answers, simulator | Simulation and scoring; not the original mesh measurements |
| Humanoid joint limits (2D check) | Saved AI answers and the checker | Scoring of the saved answers |
| Later studies: changed rover courses, blind helicopter test, found models, moving two-legged characters | Outcome tables only | The counts, not the simulations |

## Limits

Everything here is simulation, with no hardware. The six-model audit moves four joints on one side, with the body and
the sideways hip joints fixed. The percentages depend on uniform sampling and are not failure rates while walking. The
six models come from three makers. "Verified" relies on MuJoCo's distance routine and is not a formal proof. The box
check builds on known motion-bound methods; the contribution is the audit, not a new algorithm.

## Credits

- **Claude Code** wrote the original study, the six-model audit and the method video.
- **Codex** wrote the paired-leg check on the generated dog, the rover replay, the timestep study and the viewer.
- **Antigravity** (`agy`) worked with Codex on the dog and humanoid checks and built the W1–W9 research archive.

GPT-6.3 Astra reviewed the six-model audit and this page.

Code is [MIT](LICENSE); text, figures and
media are [CC BY 4.0](LICENSE-docs). Robot models in the video and figures belong to their makers and come from
[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) (BSD-3-Clause and Apache-2.0).
