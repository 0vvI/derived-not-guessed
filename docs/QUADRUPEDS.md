# One leg at a time is not enough: six public quadruped models

[Overview](../README.md) · [Protocol](QUADRUPED_PROTOCOL.md) ([as committed before the run](https://github.com/0vvI/derived-not-guessed/blob/e2965236e0fdce9713cb781987889a8317d15a84/docs/QUADRUPED_PROTOCOL.md)) · [Stored results](quadrupeds.json) · [Code](../tools/quadruped_audit.py) · [Tests](../tests/test_quadruped_audit.py) · [Video](../media/method.mp4)

![Six models, each at its deepest sampled overlap on the left side](figures/six_robots.png)

**Result.** All six models have pose pairs in which each leg passes alone and the two legs collide together. The protocol
predicted at least four of six.

## How often, and how deep

| Model | Side | Collide together, share of pairs (95% interval) | Same, half range | Deepest, full range, mm | Independent check, full range, mm |
|---|---|---:|---:|---:|---:|
| Unitree A1 | left | 691 = 3.455% (3.21–3.72) | 1.590% | 34.9 | 34.9 |
| Unitree Go1 | left | 766 = 3.830% (3.57–4.10) | 0.990% | 43.1 | 43.1 |
| Unitree Go2 | left | 683 = 3.415% (3.17–3.68) | 0.520% | 40.5 | 40.5 |
| Boston Dynamics Spot | left | 1181 = 5.905% (5.59–6.24) | 3.075% | 89.2 | 89.2 |
| Google Barkour v0 | left | 393 = 1.965% (1.78–2.17) | 0.530% | 38.2 | 38.2 |
| Google Barkour vB | left | 709 = 3.545% (3.30–3.81) | 1.150% | 36.4 | 36.4 |
| Unitree A1 | right | 691 = 3.455% (3.21–3.72) | 1.590% | 34.9 | 34.9 |
| Unitree Go1 | right | 766 = 3.830% (3.57–4.10) | 0.990% | 43.1 | 43.1 |
| Unitree Go2 | right | 665 = 3.325% (3.09–3.58) | 0.520% | 39.2 | 39.2 |
| Boston Dynamics Spot | right | 1147 = 5.735% (5.42–6.07) | 2.915% | 91.6 | 91.6 |
| Google Barkour v0 | right | 393 = 1.965% (1.78–2.17) | 0.530% | 38.2 | 38.2 |
| Google Barkour vB | right | 706 = 3.530% (3.28–3.79) | 1.150% | 36.4 | 36.4 |

- Each share is out of 20,000 pairs in which both poses had passed alone, with a gap above zero. A collision means more
  than 1 mm of overlap. The interval covers sampling error only.
- The independent check uses the same pose and shape data as MuJoCo but a different calculation. Cylinders
  become 64-sided prisms that fit inside them.
- "Half range" halves every joint range towards the standing pose. The failure is rarer there but does not go away.
- The depths are the deepest pairs found in the full-range samples, not proven maxima. On Go1 the half-range sample found
  a slightly deeper pair, 43.7 mm.
- The right side is close to a mirror image and uses the same random seed. It is a consistency check, not a replication.
- No tested pair touched at the standing pose, so none was skipped for that reason.

## What a repair by joint limits costs

We shrink the hip and knee ranges towards the standing pose until the whole box is verified.

| Model | Side | Front-hip range in the model | Verified, legs alone | Verified, legs together | Extra loss from coupling | Four-joint volume kept | ±20° swing fits | Hips-only repair |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Unitree A1 | left | 300° | 128° | **69°** | 46% | 0.3% | yes | 34° |
| Unitree Go1 | left | 297° | 110° | **65°** | 41% | 0.2% | no | 30° |
| Unitree Go2 | left | 290° | 136° | **80°** | 41% | 0.6% | yes | 38° |
| Boston Dynamics Spot | left | 183° | 74° | **52°** | 31% | 0.6% | yes | 2° |
| Google Barkour v0 | left | 256° | 117° | **80°** | 32% | 0.95% | yes | 21° |
| Google Barkour vB | left | 262° | 126° | **79°** | 38% | 0.8% | yes | 23° |
| Unitree A1 | right | 300° | 128° | **69°** | 46% | 0.3% | yes | 34° |
| Unitree Go1 | right | 297° | 110° | **65°** | 41% | 0.2% | no | 30° |
| Unitree Go2 | right | 290° | 136° | **80°** | 41% | 0.6% | yes | 38° |
| Boston Dynamics Spot | right | 180° | 73° | **52°** | 29% | 0.7% | no | 2° |
| Google Barkour v0 | right | 256° | 117° | **80°** | 32% | 0.95% | yes | 21° |
| Google Barkour vB | right | 262° | 126° | **79°** | 38% | 0.8% | yes | 23° |

- Even checking legs alone removes much of the range, because the full range lets a leg reach the trunk or a standing leg.
- Checking the legs together removes a further 29–46% of the joint range that was left. The loss is
  `1 - s_paired / s_alone`, computed before rounding. The volume kept is `s_paired^4`.
- Shrinking evenly around the standing pose is therefore an expensive repair. We have not looked for the best fixed
  limits, and we have not measured how much useful motion a check on the pair of legs would recover.
- Hip ranges are rounded and are those of the front hip. The rear hip differs slightly on Barkour v0 (255°) and on Spot's
  right side (183° against 180° in front).
- The last column shrinks only the hips and keeps the full knee range. It leaves 2–38° of hip motion. The knees alone nearly use up the clearance on Spot.
- After the repair, we drew 20,000 random poses from each box verified for both legs together. None of the tested pairs
  touched, front to rear or against fixed parts.

"Verified" is conditional on MuJoCo's distance routine, with 0.1 mm of slack. The [protocol](QUADRUPED_PROTOCOL.md)
gives the bound. Brackets on the shrink factor are in the [stored results](quadrupeds.json).

## The generated dog, checked again

The same verifier confirms the earlier repair of our own dog. The original limits give a counterexample. The narrowed
limits leave **more than 13 mm** between the foot spheres at every pose, against 14.1 mm at the closest sampled pose. The
earlier, simpler bound gave 8 mm. This covers the foot spheres only.

## Changes after the protocol

1. **A crash before any result.** A shape-type comparison failed on box shapes. Fixed, with tests for box and cylinder.
2. **The independent check was too weak.** As first specified, it could confirm that two solid shapes cross but not how
   deeply. After the first full run we added the depth from the Minkowski difference of the two shapes for that case.
   No other number changed.
3. **A 200-pair timing run** came before the 20,000-pair run. Nothing was changed between them.
4. **Code review after the results.** A second AI review (GPT-6.3 Astra) found defects in the checker. A verified
   end point could be rounded upwards, shapes with contact disabled were treated as still, the random check after repair
   skipped fixed parts, and a verified shrink factor of zero was dropped. All are fixed, and tests cover the first, second and
   fourth in the search. The rerun gave the same numbers. A third pass found that a box given in low precision could be
   wrongly verified. That is fixed and tested, and the audit never used such a box.
5. **Skipped pairs.** The code skips any moving-to-fixed pair that touches while standing, not only pairs with the trunk
   as the protocol says. No model had such a pair.
6. **Pair logging.** The protocol says the results file records every tested shape pair. It lists the front-to-rear pairs
   and any skipped pairs. Pairs between a leg and fixed parts were tested but are not listed. `Pair.alone` rebuilds them
   from the pinned models.

## Limits

- Six models, three makers. This is not a sample of all quadrupeds.
- Four joints on one side. The sideways hip joints and the body are fixed. Moving them could add or remove collisions.
- Collision shapes are simplified by the model authors. An overlap of shapes is not always an overlap of real parts.
- Uniform random poses are not walking. These shares say nothing about how often a robot would collide.
