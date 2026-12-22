# Protocol: does checking one leg at a time miss collisions in public quadruped models?

Written 21 December 2026, before any clearance was computed on these robots. Version 1 is commit `95e4bce`. This is
version 2, revised after an outside review of version 1 (GPT-6.3 Astra) and still before any run. Until then we had read
joint ranges, shape types and keyframes, and rendered the standing poses. Later changes are listed in the results.

> This is the pre-run text. The "outside review" below was by an AI model. The results page lists [what changed afterwards](QUADRUPEDS.md#changes-after-the-protocol).

## Question

On our generated robot dog, each leg passed a collision check by itself, yet the front and rear feet on one side could
occupy the same place. Was that a quirk of one generated mesh? We ask the same of simulation models that other people
built from commercial and research quadrupeds. That separate checks do not cover joint motion is well known. What we
measure is how often it matters in public models, and what a verified repair costs in range.

## Models

Every quadruped in MuJoCo Menagerie at commit `c78175e250ba36b0c131b8886bdce64eb77bb22a` whose hip-pitch and knee limits
are enabled and narrower than one full turn: **A1, Go1, Go2, Spot (no arm), Barkour v0 and Barkour vB**. ANYmal B (no
limits) and ANYmal C (±9.4 rad) have no usable range. The six models come from three makers, so they are not six
independent designs. Files, joint names and the numeric standing pose are fixed in `tools/quadruped_audit.py`, and the
results file records every tested shape pair. A model with equality constraints is dropped.

## Setup

- **Moving:** hip pitch and knee of the front and rear legs on one side. The left side is primary and the right side is
  a replication. Abduction, the other side and the base stay at the standing pose. There are no dynamics and no floor.
- **Shapes:** the model's own collision shapes (convex hulls for meshes), measured with `mj_geomDistance`. That call
  applies no contact filter, so ours is explicit: we skip pairs on the same body, parent-child pairs, pairs the model
  excludes, and pairs whose contact masks disable them.
- **Pairs touching at the standing pose:** a leg-to-trunk pair that touches while standing is skipped and listed. A
  front-to-rear pair is never skipped for that reason.

## Measures

1. **Alone.** A front pose passes if that leg clears the fixed shapes and the rear leg at its standing pose. The rear leg
   is tested the same way.
2. **Together (primary).** Draw a front pose uniformly from its joint box, and redraw until it passes alone. Do the same
   for the rear. Repeat for 20,000 pairs, seed 0. Report the share whose front-to-rear overlap exceeds **1 mm**, with a
   95% Wilson interval, and the deepest *observed* overlap. The interval covers sampling error only. The share depends on
   uniform sampling and is not a rate for any gait. Secondary: the same with the box halved towards the standing pose.
3. **Independent check.** The deepest pose for each model and side is recomputed without MuJoCo's collision code, by
   solving for the distance between the two convex shapes. Curved cylinder walls are replaced by an inscribed prism, so a
   confirmed overlap is a real one.
4. **Prediction.** At least 4 of the 6 models have a confirmed overlap on the left side. Zero hits in 20,000 pairs would
   not prove that no collision exists.
5. **Range cost.** Shrink the hip and knee ranges of both legs towards the standing pose by one factor s. Find the
   largest s for which the whole box is verified:
   - `s_alone`: each leg clear on its own;
   - `s_paired`: also clear front-to-rear for every combination of the four joints.

   The difference is the cost of coupling. Repeat with only the hips shrunk and the knees left at full range. Also report
   hip range in degrees, the retained share of the four-joint volume (s^4), and whether a ±20° hip swing at the standing
   knee angle still fits.

## Verifying a whole box

For a cell with centre q and half-widths h (radians), a shape pair is clear everywhere in the cell if

    gap(q) > sum over the moving joints of rate_j * h_j + 0.1 mm

where the sum covers **both** legs, and rate_j is an upper bound on the distance from joint j's axis to any point of the
shape. The gap is the signed surface distance. Every pair is tested with its own bound. Cells that fail are split along
the joint that contributes most. Each box gets one of three answers:

- **verified**: all cells are clear;
- **counterexample**: some pose touches or overlaps;
- **undecided**: 300,000 cells were not enough.

Only "verified" raises the lower end of the search over s, and only a counterexample lowers the upper end. We stop at a
bracket of 0.01, or report the wider bracket. "Verified" is conditional on MuJoCo's distance routine. It is not a proof
in exact arithmetic.

## Controls

- Planar legs with a closed-form answer, on both sides of the contact angle.
- Random moves that test the movement bound.
- Our own dog, foot spheres only: the original limits must give a counterexample and the repaired limits must verify.
- After repair, 20,000 random poses from the verified box must show no overlap.

## Related work

Configuration space (Lozano-Pérez 1983). Self-collision checking for humanoids (Kuffner et al. 2002). MoveIt's sampled
self-collision matrix. Motion bounds for exact collision checking of paths (Schwarzer, Saha and Latombe). Certified
collision-free regions in configuration space (C-IRIS, Amice et al.). Our box check is a simple relative of the last two.
We claim no new algorithm.

## Limits

This says nothing about the robots' own controllers, which are expected to avoid such poses. It is not a defect in the
Menagerie models: a joint range is not a promise that every combination is free of collisions.
