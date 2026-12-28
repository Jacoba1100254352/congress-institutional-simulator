# Does the executive-choice result extend to ordinary bills?

This diagnostic is separate from the [original fit](../presidential-choice-study-specification.md).
It uses the same definitions, data, logistic penalty, feature scaling,
probability clipping and decision population. The unit is a presented
measure with an executive disposition. A veto remains an event after an
override. The data exclude measures that never reached a decision.
A model of choice here cannot validate the earlier legislative stages.

## Exposure and primary comparison

Recorded before fitting these extensions. The previous report's two
temporal tests and the composition of all eleven Congresses are known.
There were 47 events in 4,208 observations from the 108th through 118th,
including 12 vetoed joint resolutions and one vetoed bill in the last
Congress. Several periods have no events. This is a retrospective
sensitivity check. It does not amend the original gate.

Refit M2 after excluding joint resolutions at **both** training and
scoring. Compare on H.R. and S. measures with a forecast of the historical
bill veto rate, using (training events + 0.5)/(training bills + 1).
The primary outcome is the difference in mean natural-log loss per
test bill, M2 minus this baseline, giving equal weight to each Congress
from 111 through 118. Start with three complete training Congresses.
Use expanding windows from the 108th, always predicting the next whole
Congress. Report each period, an equal-measure average, the range after
leaving one *test* Congress out, and the results excluding the two
previously scored periods. The retained training sets remain historical.
Periods share training data. The range describes dependence on test
composition. It is not a confidence interval.

## Diagnostics

* At each origin, fit full M1 and M2 and score them on all measures, bills
  and joint resolutions separately. Reproduce the stored 116th and 118th
  probabilities at published precision. Compare with the pooled unadjusted
  rate M0, the class-specific smoothed rate, and M1. Within a class,
  also refit on that class alone. Omit a refit if training outcomes are
  constant. Keep the denominator and the other models.
* Tabulate mean log loss, Brier score, average probability minus observed
  rate, counts, event and nonevent loss totals, leave-one-measure ranges
  at each test and the contribution of each class to the original gain.
  Report class rate with one rather than one-half added to both counts
  as a smoothing sensitivity. Report the existing simulator constant as
  a separate reference for its original population mismatch.
* Show whether support features add predictive information beyond M1.
  A better pooled average alone is insufficient to generalize to ordinary
  bills. Reversals, zero-event periods and sensitivity to individual
  vetoes limit any interpretation. No output changes the simulator.

Inputs and code are the public pinned panels and the executable at
`3ad9f94`. Preserve all original forecasts and identify rebuilt outputs by
separate names and SHA-256. No later Congress enters this diagnostic.
