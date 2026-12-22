# One leg at a time is not enough: six public quadruped models

[Overview](../README.md) · [Protocol](QUADRUPED_PROTOCOL.md) · [Stored results](quadrupeds.json) · [Code](../tools/quadruped_audit.py) · [Tests](../tests/test_quadruped_audit.py) · [Video](../media/method.mp4)

![Six robots, each at its deepest observed overlap](figures/six_robots.png)

**Result.** All six models have pose pairs in which each leg passes alone and the two legs collide together. The protocol
predicted at least four of six.

## How often, and how deep

| Model | Side | Collide together, share of pairs (95% interval) | Same, half range | Deepest, mm | Independent check, mm |
|---|---|---:|---:|---:|---:|
| Unitree A1 | left | 3.45% (3.21–3.72) | 1.59% | 34.9 | 34.9 |
| Unitree Go1 | left | 3.83% (3.57–4.10) | 0.99% | 43.1 | 43.1 |
| Unitree Go2 | left | 3.42% (3.17–3.68) | 0.52% | 40.5 | 40.5 |
| Boston Dynamics Spot | left | 5.91% (5.59–6.24) | 3.08% | 89.2 | 89.2 |
| Google Barkour v0 | left | 1.97% (1.78–2.17) | 0.53% | 38.2 | 38.2 |
| Google Barkour vB | left | 3.55% (3.30–3.81) | 1.15% | 36.4 | 36.4 |
| Unitree A1 | right | 3.45% (3.21–3.72) | 1.59% | 34.9 | 34.9 |
| Unitree Go1 | right | 3.83% (3.57–4.10) | 0.99% | 43.1 | 43.1 |
| Unitree Go2 | right | 3.33% (3.09–3.58) | 0.52% | 39.2 | 39.2 |
| Boston Dynamics Spot | right | 5.73% (5.42–6.07) | 2.92% | 91.6 | 91.6 |
| Google Barkour v0 | right | 1.97% (1.78–2.17) | 0.53% | 38.2 | 38.2 |
| Google Barkour vB | right | 3.53% (3.28–3.79) | 1.15% | 36.4 | 36.4 |

- A collision means more than 1 mm of overlap. Each row has 20,000 pairs. The interval covers sampling error only.
- "Half range" halves every joint range towards the standing pose. The failure is rarer there but does not go away.
- The right side is close to a mirror image and uses the same random seed. It is a consistency check, not new evidence.
- No tested leg-to-trunk pair touched at the standing pose, so none was skipped for that reason.

## What a repair by joint limits costs

We shrink the hip and knee ranges towards the standing pose until the whole box is verified.

| Model | Side | Hip range in the model | Verified, legs alone | Verified, legs together | Extra loss from coupling | Four-joint volume kept | ±20° swing fits | Hips-only repair |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Unitree A1 | left | 300° | 128° | **69°** | 46% | 0.3% | yes | 34° |
| Unitree Go1 | left | 297° | 110° | **65°** | 41% | 0.2% | no | 30° |
| Unitree Go2 | left | 290° | 136° | **80°** | 41% | 0.6% | yes | 38° |
| Boston Dynamics Spot | left | 183° | 74° | **52°** | 31% | 0.6% | yes | 2° |
| Google Barkour v0 | left | 256° | 117° | **80°** | 32% | 0.9% | yes | 21° |
| Google Barkour vB | left | 262° | 126° | **79°** | 38% | 0.8% | yes | 23° |
| Unitree A1 | right | 300° | 128° | **69°** | 46% | 0.3% | yes | 34° |
| Unitree Go1 | right | 297° | 110° | **65°** | 41% | 0.2% | no | 30° |
| Unitree Go2 | right | 290° | 136° | **80°** | 41% | 0.6% | yes | 38° |
| Boston Dynamics Spot | right | 180° | 73° | **52°** | 29% | 0.7% | no | 2° |
| Google Barkour v0 | right | 256° | 117° | **80°** | 32% | 0.9% | yes | 21° |
| Google Barkour vB | right | 262° | 126° | **79°** | 38% | 0.8% | yes | 23° |

- Even checking legs alone removes much of the range, because the full range lets a leg reach the trunk or a standing leg.
- Checking the legs together removes a further 29–46% of what was left.
- Fixed limits are therefore a poor repair for these models. They must hold for the worst combination of all four
  joints. A check on the pair of legs, at planning time or run time, would not need to give up this motion. We have not
  built or tested one.
- The last column shrinks only the hips and keeps the full knee range. It leaves 2–38° of hip motion.
- After the repair, 20,000 random poses from each verified box showed no overlap.

"Verified" is conditional on MuJoCo's distance routine, with 0.1 mm of slack. The [protocol](QUADRUPED_PROTOCOL.md)
gives the bound. Brackets on the shrink factor are in the [stored results](quadrupeds.json).

## The generated dog, checked again

The same verifier confirms the earlier repair of our own dog. The original limits give a counterexample. The narrowed
limits leave **more than 13 mm** between the foot spheres at every pose, against 14.1 mm at the closest sampled pose. The
earlier, simpler bound gave 8 mm. This covers the foot spheres only.

## Changes after the protocol

1. **A crash before any result.** A shape-type comparison failed on box shapes. Fixed, with tests for box and cylinder.
2. **The independent check was too weak.** As registered, it could confirm that two solid shapes cross but not how
   deeply. After the first full run we replaced that case with the exact depth from the Minkowski difference of the two
   shapes. No other number changed.
3. **A 200-pair timing run** came before the 20,000-pair run. Nothing was changed between them.

## Limits

- Six models, three makers. This is not a sample of all quadrupeds.
- Four joints on one side. The sideways hip joints and the body are fixed. Moving them could add or remove collisions.
- Collision shapes are simplified by the model authors. An overlap of shapes is not always an overlap of real parts.
- Uniform random poses are not walking. These shares say nothing about how often a robot would collide.
