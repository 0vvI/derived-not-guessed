# Deviations from the pre-registrations

> "Pre-registered" in this file means fixed in a local file before the run. Nothing was filed with an outside registry.

Part 1: deviations from prereg.json (v1 and v2). Part 2: deviations from prereg_v3.json and prereg_v3b.json (v3, v3b).

## Part 1 · v1 and v2

- **D-1:** the fighter's strut bump is the visible piston length, read by hand from `study/measure/fx_gear_crops.png` (not shipped) (nose
  0.020, main 0.030 mesh units). The automatic clearance caught the fork and the strut.
- **D-2:** full-size lengths come from the asset records: rover 7.0 m (prereg 7.85) and dog 0.9 m (prereg 0.98).
  Verdicts do not depend on size, by Froude scaling.
- **D-3:**
  - The R2 window ends where the first log is reached. The frozen course puts the logs inside the 4 τ window.
  - R2 heave is measured at the centre of mass, not at the body origin.
- **D-4:** the D2 crouch is checked as the (hip, knee) pair that lowers the hip axis with the foot kept below it.
  Knee flexion alone cannot keep the foot below.
- **D-5** (before any dog answer was scored): joint-housing exclusion radii set to the measured outer extent plus a
  0.005 seam ring (hip 0.080), and the voxel from 0.0015 to 0.0010.
- **D-6** (after all dog answers were scored, found while preparing the clips): the dog contact solids were hollow.
  - **The fault:** they were voxelised from the mesh vertices only, and at 1 mm the vertex shell has gaps, so the
    fill step never filled. Every part was a one- or two-voxel shell (deepest reading 0.0014–0.0024). The test
    therefore measured surface proximity, and a leg swung through the body read as free.
  - **The repair** (`study/dog_solid.py`):
    - sample every triangle at 0.5 mm;
    - close and fill the whole dog: 2.17 M shell voxels become 75.5 M filled;
    - label each filled voxel by its nearest labelled vertex;
    - read penetration in the static solid of each leg (body plus the other legs).
  - **Corrections made along the way:**
    - The surface reading is subtracted: the threshold is 0.002 L + one voxel, because a surface sample reads one
      voxel (the rest pose reads exactly that).
    - The knee ring is 0.050, as its own rule gives (0.045 + 0.005); it had been set to 0.045.
    - In the leg band below the body's underside, material near the leg belongs to the leg. This keeps the knee cap's
      outer rim on the thigh.
  - **Effect:** derived limits hip −48°–37°, knee −10°–77°. Before D-6 they were −66°–118° and −88°–131°, from noise
    cells.
  - **Archive:** the pre-D-6 grids are kept as `study/results/dog_contact_D5.npz`. The pre-D-6 dog verdicts are void.
  - **Remaining biases,** all lenient and shared by both arms:
    - the effective threshold is 0.002–0.003 L;
    - the static depth field treats a leg's own rest volume as empty;
    - a shin entering its own hip housing counts as penetration.
- **D-7 (found by the review): D2 is a ¾ crouch, not the frozen lying-down pose.**
  - `study/prereg.json` asks for the hip axis lowered to the housing radius + 0.02 L.
  - The code (`study/dog.py` `crouch_pose`, frac 0.75) and the informed prompts used ¾ of the standing hip height. The
    ¾ value was set in `study/predict/make_prompts.py`, hashed at 06:51, before the first prediction.
  - Under D2 as written, every dog parameter set fails (above).
- **D-8 (found by the review): the informed prompts state test numbers.** `study/prereg.json` says the informed variant
  gives "no formulas and no thresholds". The prompts gave:
  - the rover's ledge height and speed and the log height;
  - the fighter's sink speed and lift = weight;
  - the dog's ¾ crouch and ±20° swing.

  So "informed" means "told the tests".
- **D-9: how the four legs' free boxes combine into one shared range.** `study/prereg.json` says "per leg" and does not
  say how.
  - The code intersects each leg's own largest box: hip −48°–37°.
  - The largest box on the combined grid would give hip −48°–76° with the same knee range.
  - No answer's verdict depends on it: every answer is checked against each leg's own grid.
- **D-10: the half-step "metric moves more than 2% of its threshold" rule was not implemented;** only pass/fail flips
  were checked.
  - Checked afterwards: every passing derived and withheld run is within 2%.
  - One exploratory informed answer is inconclusive (above).
- **D-11: answers with a missing closing brace were repaired rather than retried once.** Three Opus answers were
  affected, and their content is unchanged.
- **D-12: `study/score.py` was edited at 07:17:55, after the v2 hash.** The edit skips note keys (names starting "_") in
  the derived file. No test logic changed.
- **D-13: smaller implementation points.**
  - F3 reads heave at the body origin and the pitch speed as pitch rate × L/2.
  - The derived tabletop dog's static torques are 37% (hip) and 9% (knee) above the Froude-scaled full-size values,
    because a fixed position gain is used. Both sizes pass D3.
  - Neither changes a verdict.
- **v2:** condition W, R0/F0, the new R3 and F2, amendment A2 and the derived fighter ζ ≥ 1, as above.

---

## Part 2 · v3 and v3b (prereg_v3.json, frozen 13:44 EST, 18 Dec)

### V3-D1: the bomber's measured centre of mass is behind its main wheels (about 14:12, during measurement, before any simulation or prediction)

- **Found:** filled at uniform density, the cleaned and levelled bomber puts its centre of mass at y = -0.037 mesh units,
  0.045 (1.5 m at full size) behind the main wheels (y = -0.082). The nose wheel is at y = -0.354. As measured, the
  bomber cannot stand on its tricycle gear: it would sit on its tail. The frozen derived rule gives a negative nose-gear
  load. The uniform-density rule worked for the fighter (nose gear 19% of the weight), but this bomber's long tail and
  large fins hold much of its volume, while its real mass would sit in the engines, wings and nose.
- **Not in the gate:** the frozen feasibility gate lists only bombs, the wheel finder and strokes. It should also have
  required the centre of mass to lie between the centreline gear and the main pair.
- **Reported both ways:**
  1. **Pre-registered analysis:** the bomber is dropped under the gate's intent. v3 is the helicopter alone (its
     centre of mass lies 0.024 behind the main wheels, between them and the tail wheel, which carries 5% of the weight).
  2. **Deviation analysis:** the bomber stays in, with the centre of mass moved forward along y to where the nose gear
     carries 10% of the static weight. That is the middle of the usual 8–15% design range. x and z keep their
     measured values (z = 0.126), and so does the inertia box. Its results are always shown separately, labelled V3-D1.
- **Why both:** dropping the machine leaves a one-machine test. Keeping it with a design-rule centre of mass changes
  shared geometry after the freeze, but before any outcome was seen, and it changes both arms equally.
- **Update 1.**

### V3-N1: two stroke readings within 20% of each other (a gap in the prereg, filled before the second reading arrived)

The prereg says what to use when the readings differ by more than 20% (the smaller), but not when they agree. The
mean is used (`study/measure/finalise.py` (not shipped), written at about 14:20, before the second reader returned).

### V3-N2: pre-registered decision rules with one machine

If the bomber is dropped (V3-D1, analysis 1), H1's "at least 3 of 4 derived cells" becomes "both derived cells" (the
same bar, rounded up). H3 and H2 keep their thresholds over 14 and 21 answers. The deviation analysis (both machines)
uses the rules as written.

### V3-F1: v3 halted after step 2, before any prediction (14:45): the frozen F tests are close to infeasible on both machines

- **Final strokes** (two readings differed by more than 20% on every gear, so the smaller is used, as frozen;
  `study/v3/measure/strokes_reading{1,2}.json`):

  | Gear | Stroke, mesh units | At full size |
  |---|---|---|
  | Bomber nose | 0.010 | 0.34 m |
  | Bomber main | 0.006 | 0.20 m |
  | Helicopter main | 0.005 | 0.07 m |
  | Helicopter tail | 0.009 | 0.13 m |

  The fighter's are 0.37 and 0.55 m.
- **Derived arm** (`study/v3/results/derived_v3_scores.json`): passes none of its 4 cells (all 4 inconclusive). At dt the
  struts strike their stops (1.01–1.31 of travel); at dt/2 the bomber's stay within 0.94. Nothing settles within
  3 τ (3.5–5.5 τ at dt, 3.7–6.0 τ at dt/2).
- **Why:** the first touchdown stays inside the travel (helicopter 0.079 of 0.107 m, bomber 0.129 of 0.302 m). But the
  test's lift is a constant upward force equal to the weight for 1.5 τ. After any rebound the airframe is effectively
  weightless and floats up at about 0.8 m/s. It is still airborne when the lift runs out, so it falls back harder
  than the design drop. The fighter survived this (amendment A2 noted the rebound) because its struts are 3–5 times
  longer. The 3.05 m/s sink speed is also fixed in absolute terms across machines, so the smaller helicopter gets a
  relatively harsher test.
- **Existence check** (no answers involved; `study/v3/feasibility_grid.py`, `study/v3/results/feasibility_grid.json`): the derived
  stiffness was scaled ×0.5–4 and the damping ratio set to 0.5–8, with the static pose kept at q = 0.
  - Helicopter: 0 of 20 settings pass.
  - Bomber: 2 of 20 pass (stiffness ×2 or ×4 with ζ = 8).
  - Nearly every failure is F3.
- **Consequence:** with these tests, the 84 predictions would mostly measure a floor effect, the failure mode of v1.
  No prediction has been requested, and nothing frozen was changed. v3 waits for the author's choice:
  1. run as frozen anyway;
  2. stop v3 and report this finding;
  3. a v3b drop test, frozen before any derived rerun, whose lift model does not keep pushing after the first impact
     (for example lift = weight only until the first peak compression, the effect of the certification
     reduced-mass method). Its existence check would come first, and it would be labelled post-hoc with respect to
     the derived results above.

### V3-F2: under the v3b drop test every v2 fighter answer passes (about 15:12; information only, no rule changed)

- **Test:** `study/v3/regress_fighter_b.py`, writing `study/v3/results/regress_fighter_b.json`, with the same 44 answers and parameters
  as v2.
- **v2 fighter, functional:** 27 of 44. All 12 W failures and the 5 plain failures came from F2 (9 of the W failures also from F3; none from F0): the struts
  bottomed or kept bouncing when the airframe floated after the first touchdown and fell back as the lift ran out.
- **Under v3b** (lift removed at the end of the impact stroke): 44 of 44 pass at both time steps, with no
  inconclusive results (withheld 14/14, plain 14/14, informed 14/14, derived 2/2).
- **Consequence for the headline:** the fighter's v2 gap between W and informed (88 percentage points) depends on the
  lift schedule. v2's lift is held at weight for 1.5 τ, so a rebound becomes a second, harder drop; a reduced-mass
  lift model has no such phase. The rover and dog results come from other tests and are unaffected. RESULTS.md
  must say this next to the headline.
- **For v3b:** the test still runs as frozen on the bomber (the only machine through the gate). It may separate the
  arms only through F0 (declared travel against the measured stroke) and F1 (static height). That is the intended
  information: how much of the advantage of geometry survives a test without the lift artefact.

### Record corrections after the fresh-context Opus 5.5 check (15:45)

- `study/prereg_v3b.json` says it was written "about 15:10"; its file time is 15:06:30, which is authoritative. The file
  stays frozen and unedited.
- **`study/v3/score_v3b.py` truncated `study/results/scores_v3.json` (not shipped) to 0 bytes as a side effect.** No v3 (non-b) prediction
  scores ever existed, so nothing was lost. The empty file was removed.
- **`study/FROZEN_v3b_score.sha256` lists a bare file name.** Check it from `study/v3/`.
- The checker's corrections to RESULTS.md are applied (H3 "not supported", the 10/14 sensitivity attributed to the
  larger reading on each gear, the derived arm "inconclusive", and two caveats).

## Publication copy, 22 December 2026

This public repository is a cleaned copy of a private one. Before publication, the git history was rewritten to do three
things:
- remove the local folder path from 30 archived prompt files, so each picture path now starts at the project folder;
- drop one internal planning note;
- add credit lines to five commits made with Antigravity or Codex.

Commit dates and titles are unchanged, but commit IDs are new. The 30 prompts no longer match their original frozen
hashes. `tools/check_hashes.py` reports them as "local folder path removed" and checks them against new hashes. All
other archived files are byte-identical. Commit dates come from the author's machine and are not independent proof of
timing.
