# Joint tactics and subsequent review

Recorded after the fixed replication at `7cfa735`, before generating the
new panels. This is a synthetic sensitivity experiment. It is exploratory
with respect to the exposed 18 original cells. Positive excess in the
medium-information, budget-four input and harm cell is already known.

## Question and comparisons

Can combining tactics on an equal resource budget yield greater *mean*
degradation than the most damaging individual tactic available on each
proposal? Can decision review reduce adverse outcomes after the shock?
A synthetic coordinated actor seeks the adverse outcomes defined in the
original runner. It acts on every case according to the assigned plan.
There is no learned optimization, real resource calibration or inference
about strategic intent.

Use the A9 runner at `3ad9f94`, SHA-256
`bd9bdd9260b30d1c86ae35a02a5135424cf8a8c9f1e795967014c8b6f15364ec`.
Generate an isolated copy under `out` with explicit parameter changes.
Check the unmodified setting on an original seed before launching. Keep
the source tree, paper campaign and retained replication outputs intact.
The base design has three portfolios in the following order.

| Tactics in allocation order | Process | Action |
|---|---|---|
| A1, A2 | Pairwise alternatives, multiround amendments | Clone or decoy pressure, then poison or sequencing pressure |
| A3, A4 | Objection, citizen panel and harm review | Change the reported public signal and affected-group assessment |
| A5, A6, A8 | Capacity-limited review with an overflow path | Add workload, camouflage private interests and distort the public signal |

Each portfolio uses medium and high information with joint budgets of 4,
8 and 12 units. Resource units are synthetic and specific to these response
functions. Each comparison contains one no-intervention baseline, a joint
plan, all constituent tactics individually at the **full** budget, and
each individually at its **allocated** budget. Hold world, target,
starting policy, and initial random stream fixed within comparisons.
The original simulator can consume random draws differently along
different procedural branches. Information changes parameters as well as
targeting, including the baseline amendment pathway for A1+A2.

Sample two independent panels A and B of 30 distinct base seeds each,
integer sequences 20261228001–20261228030 and 20261229001–20261229030.
Generate five worlds per seed with 101 members and 60 proposals per world.
Preserve the existing world and vote mixing functions and test that
world seeds are distinct across both panels. A world recurs across
conditions within portfolio. Repeated stream identifiers inside a seed
are allowed and are not independent observations. Use one worker per
JVM. Analyze each panel separately.

## Outcome definitions and inference

The primary quantity for each cell is the mean of the original nonnegative
mixed degradation minus the largest same-case full-budget single degradation.
Use the original adverse score, including its selection-specific weights.
A per-proposal maximum uses hindsight. Also report loss relative to the
strongest fixed action in the cell, loss above the sum of allocated
components, unclipped differences, administrative workload and the
change in enacted affected-group harm per submitted proposal. For
selection and amendment use the enacted text's attributes. For the two
signal families use latent group support and harm when a proposal passes.
Keep group identifiers as simulated labels. They supply no population weights.

A strict unique failure requires a mixed failure and no full-budget
single failure. Count the reverse and the overlap. Preserve the original
0.020 loss floor and portfolio-specific failure definitions. Keep the
separate 0.010 excess threshold. Report actual positive excess as well.
Summarize empirical medians, 95th percentiles and maxima from all cases
within a cell and panel, including zeros. Use the nearest-rank definition
for the 95th percentile and average the middle pair for an even median.
Report variation in seed-specific medians and worst cases. Check budget
reversals without assuming monotonicity. Preserve a trace of a strict
failure, or the highest excess if none occurs, for every reference cell.

Use a two-sided 95% Bonferroni family of Student intervals across all
192 cells and both panels (384 primary contrasts). The base seed,
with 300 cases in each cell, is the independent unit. These intervals
approximate Monte Carlo variation. Dependence between cells does not
require independence for the multiplicity correction. Secondary results
are descriptive. Use positive simultaneous lower limits in both panels
as the criterion for a repeatable positive mean in a given cell. A robust
claim about the exposed setting also requires survival across its
applicable specifications. Report failures, nulls, and reversals.

## Variations

Change one specification at a time from the reference unless specified.
All variants retain raw spend and apply any conversion equally to single
and joint controls. There are nine settings across all 18 cells (162),
and 30 additional targeted contrasts.

1. **Reference.** Original allocation, processing and prepared cases.
2. **First priority.** Reserve one unit per component and assign the
   entire remainder to the first component.
3. **Last priority.** Same rule favoring the final component. Retain
   duplicate allocations at low budgets as design checks.
4. **First costly.** Two units per effective dose of the first tactic,
   rounded down after allocation.
5. **Last costly.** Same conversion for the final tactic.
6. **Coordination cost.** For a plan with multiple active tactics,
   charge one unit of setup per active tactic before applying its dose.
   An allocated unit can therefore buy no effective pressure. Singles
   incur no coordination loss. This is an explicit penalty on mixtures.
7. **Institution.** Replace pairwise choice with the alternative closest
   to the chamber median for A1+A2. For A3+A4 use ordinary majority at
   the high-harm gate. For A5+A6+A8 use the standard voting strategy on
   overflow. Keep the same institution within each paired comparison.
8. **Group exposure.** Raise concentrated harm by 0.10 and lower
   affected-group support by 0.10 on every latent proposal, clipping
   both to the unit interval.
9. **Unconditioned.** Use the baseline proposal-shock distribution
   without the index-based construction of favorable or high-risk cases.
10. **No cross term** (six A1+A2 cells). Remove the explicit joint
    terms in poison, overload and bad-faith responses. Sequential
    dependence remains.
11. **Noisy targeting** (12 A3+A4 and A5+A6+A8 cells). Flip the actor's
    latent high-risk classification with probability 0.25 using a shared
    bill draw. The parity cue in A4 remains. Outcomes use uncorrupted
    risk. This changes the information available for targeting, in
    addition to the existing medium and high response assumptions.
12. **Lower and higher capacity** (12 A5+A6+A8 cells). Compare initial
    capacity and service of 12/2.4 and 36/7.2 to 18/3.6. Coverage remains
    0.72. The original recovery ceiling is 240 cycles.

## Recovery experiment

Replay mixed decisions in the reference and both capacity variants.
A replay is a fresh isolated decision at the original status quo.
It cannot undo downstream policy effects or supply institutional
authority to revisit a law. Keep the original unexposed decision fixed
for measuring loss. Do not use the failure label to select cases.

* Start after the 60-case shock. The finite-capacity process must
  first drain to its original readiness criterion. Use its actual
  mixed-arm recovery cycles. If readiness is unobserved by 240, no
  replay occurs. Other processes can begin immediately. Compare with
  leaving every initial outcome in force after the queue clears.
* Allow one case per cycle at elapsed cycles 0, 6, 24, 60, 120 and
  240, holding unreached decisions fixed. Rebuild the corresponding
  process for a new hearing stream. Additional flooding has stopped.
  Compare full removal at the original vote seed (mechanical check),
  full removal with fresh shocks, and half the original dose of each
  remaining tactic, rounded down, with the same fresh shocks. Use
  FIFO order for all three. Also test half pressure with priority
  for higher reported affected-group harm, breaking ties by index.
  Keep common random starts within the same order and bill.
* Report reviewed cases, original failures still present, resolved
  failures, new failures, residual degradation and review cost per
  original proposal. Compare with the original no-intervention
  decision and with the neutral fresh re-vote. Show the net result
  even when a new hearing makes matters worse. Evaluate the
  no-intervention hearing at the same stream and schedule for the
  fresh comparison. The replay concerns the mixed path only.
  No post-review dominance claim over singles follows.

The manuscript decision uses the [existing criteria](../go-no-go.md).
These tests supply evidence on the coded mechanisms only. A queue
returning to readiness and a corrected outcome are separate events.
