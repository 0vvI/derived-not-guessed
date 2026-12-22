# Derived, not guessed

**Joint limits can pass a collision test and still let a robot's legs hit each other.** This project finds that failure
in simulation models, measures it, and checks repairs over whole ranges of motion instead of sampled poses.

<img src="media/paired-legs.gif" width="840" alt="Spot simulation model. The front and rear legs move to two poses that each pass alone. Together, the front foot ends up 89 mm inside the rear thigh.">

[**Watch the 78-second method video**](media/method.mp4) · [Results](docs/QUADRUPEDS.md) · [Protocol, written before the run](docs/QUADRUPED_PROTOCOL.md)

## The finding

We first saw this on a generated 3D robot dog: every leg passed its own check, yet two feet could overlap by 81 mm. To
see whether that was a quirk of one mesh, we ran the same test on six public models of commercial and research robots.
All six fail the same way.

| Public model (MuJoCo Menagerie) | Pose pairs that pass alone but collide together | Deepest overlap seen |
|---|---:|---:|
| Unitree A1 | 3.5% | 35 mm |
| Unitree Go1 | 3.8% | 43 mm |
| Unitree Go2 | 3.4% | 41 mm |
| Boston Dynamics Spot | 5.9% | 89 mm |
| Google Barkour v0 | 2.0% | 38 mm |
| Google Barkour vB | 3.5% | 36 mm |

Each row uses 20,000 random pose pairs for the front and rear leg on the left side. A second method, which does not use
MuJoCo's collision code, reproduced the deepest overlap for every model.

These are not faults in the robots. Their controllers are expected to avoid such poses. The fault is in a test that
moves one leg at a time and reports a pass.

## The method

<img src="docs/figures/box_check.png" width="840" alt="A map of front and rear hip angles split into boxes. Large boxes are verified clear. Small boxes gather around the collision region.">

1. **Find it.** Pick poses that pass alone, then test them together.
2. **Check whole ranges.** Measure the gap at the centre of a box of poses and subtract the farthest both legs can move
   inside that box. If the result is still positive, the whole box is clear. If not, split it and repeat.
3. **Price the repair.** Shrink the joint limits until the whole range is verified, then report what was lost.

On the generated dog, narrowing the hips from 85° to 55° keeps the required crouch and swing and leaves more than 13 mm
between the feet at every pose in the range. On the public models the same idea is expensive: uniformly tightened limits
keep under 1% of the four-joint volume. There, testing legs in pairs matters more than tighter fixed limits.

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

<img src="media/rover-comparison.gif" width="640" alt="Two suspension setups of a 7 m rover crossing bars. The lower one passes its travel limit.">

The dog came out of a wider question: can an AI model guess the physical settings of a 3D machine, or should they be
computed from its geometry? The answers depended heavily on the test.

- **The load model.** Changing when lift was released in a landing test raised aircraft passes from 27 to 44 out of 44,
  with no change to the settings.
- **The timestep.** A coarse timestep passed 0 of 20 helicopter settings. The finest passed 15.
- **The information given.** Guesses from appearance passed 3 of 14 rover tests. Guesses given the measurements and the
  requirements passed 14 of 14, the same as computed settings. We found no general advantage for computing them.

[Rover study](docs/COMPARISON.md) · [Full research record, including null results](docs/PROGRAM.md)

## What you can check yourself

| Part | Inputs in this repository | What you can rerun |
|---|---|---|
| Six public quadrupeds | Code and results; models are a free download | Everything |
| Generated dog and rover | Measured geometry, saved AI answers, simulator | Simulation and scoring; not the original mesh measurements |
| Aircraft | Measured geometry, saved AI answers, simulator | Simulation and scoring; not the original mesh measurements |
| Two-legged characters | Pass/fail tables only | The counts, not the simulations |

## Limits

Everything here is simulation, with no hardware. The six-model audit moves four joints on one side, with the body and
the sideways hip joints fixed. The percentages depend on uniform sampling and are not failure rates while walking. The
six models come from three makers. "Verified" relies on MuJoCo's distance routine and is not a formal proof. The box
check builds on known motion-bound methods; the contribution is the audit, not a new algorithm.

Designed and directed by the repository owner, written with AI coding agents. Code is [MIT](LICENSE); text, figures and
media are [CC BY 4.0](LICENSE-docs). Robot models in the video and figures belong to their makers and come from
[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) (BSD-3-Clause and Apache-2.0).
