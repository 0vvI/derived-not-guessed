# Protocol: does a one-leg-at-a-time check miss collisions on real quadrupeds?

Written 21 December 2026, before any clearance was computed on these robots. Only the joint ranges, collision-shape
types and keyframe names had been read. Changes after this commit are listed at the end of the results page.

## Question

On our generated robot dog, each leg passed a collision check by itself, yet the front and rear feet on one side could
occupy the same place. Was that a quirk of one generated mesh? We ask the same question of quadruped models that other
people built from real robots.

## Robots

All quadrupeds in MuJoCo Menagerie at commit `c78175e2`. A robot enters the main count if its model gives finite hip and
knee ranges narrower than one full turn. The others are listed as "no usable range" and are not scored.
Expected: A1, Go1, Go2, Spot, Barkour v0, Barkour vB in; ANYmal B and C out. One model file per robot (Spot without arm).

## Setup

- Moving joints: hip pitch and knee of the front and rear legs on one side (4 joints). The abduction joints and the
  other side stay at the standing pose. The base is fixed. No dynamics, no floor.
- Standing pose: the model's own keyframe. If it has none, the keyframe in its companion MJX or scene file.
- Shapes: the model's own collision shapes, measured with `mj_geomDistance`. MuJoCo uses convex hulls for meshes.
- Shape pairs ignored: same body, parent and child bodies, pairs excluded by the model, and pairs already touching in
  the standing pose. Ignored touching pairs are reported.

## Measures

1. **Passes alone.** A front (or rear) leg pose passes if that leg clears the trunk and all other legs at standing pose.
2. **Fails together (primary).** Draw front and rear poses independently and uniformly from the poses that pass alone.
   Report the share of 20,000 pairs in which the two legs overlap, with a 95% Wilson interval, and the deepest overlap.
   Seed 0. The share depends on uniform sampling and is not a rate for any gait.
3. **Prediction.** The failure appears (share above 0) on at least 4 of the 6 robots. Fewer than 2 would mean our dog was
   a quirk.
4. **Repair with a certificate.** Shrink both legs' hip and knee ranges towards the standing pose by one factor
   s in [0, 1]. For a given s, branch and bound over the 4-joint box returns one of three answers:
   - *certified*: in every cell, the centre distance exceeds the farthest any leg point can move within the cell;
   - *counterexample*: a pose with overlap;
   - *undecided*: the cell budget ran out.
   Report the largest certified s found by bisection to 0.01, and the smallest s with a counterexample.
   The movement bound for a cell with half-widths a (hip) and b (knee) is `rho_hip * a + rho_knee * b` per leg, where
   rho is the largest distance from that joint's axis to any point of the leg shapes it moves, over the knee range.

## What this can and cannot show

It can show whether checking legs one at a time is enough on models of real robots, and how much range a uniform repair
costs. It says nothing about the robots' own controllers, which are expected to avoid such poses, and it is not a defect
in the Menagerie models: a joint range is not a promise that all combinations are collision-free. Certificates cover the
two legs on one side with abduction fixed, in the model's collision shapes, up to the numerical accuracy of the distance
routine.
