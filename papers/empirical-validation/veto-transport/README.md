# How much of the veto result travels to ordinary bills?

**Keep this as an executive-choice diagnostic.** The bill-only refit has
lower mean log loss in six of eight periods. Its mean Brier score is worse.
Only nine ordinary bills in these tests were vetoed. The support signals
are available after legislative selection. The experiment leaves selection
into presentment, presidential strategy and institutional reform untested.

## Where the original gain came from

The [original report](../../../reports/presidential-choice-study.md) compared
the model with final-vote support (M2) to a pooled historical frequency (M0).
Every published probability for 640 measures in the 116th and 118th was
reproduced at 12 decimal places. In the 118th, 12 of 13 vetoes involved
joint resolutions. The remaining measure was S. 4199. These are the
[Senate's listed vetoes](https://www.senate.gov/legislative/vetoes/BidenJR.htm).

| 118th test set | Vetoes / measures | M0 | By class | M2 | Share of total M0 to M2 gain |
|---|---:|---:|---:|---:|---:|
| H.R. and S. | 1 / 270 | .02626 | .02475 | .00856 | 8.5% |
| Joint resolutions | 12 / 17 | 3.35391 | 1.76784 | .31952 | 91.5% |
| Combined | 13 / 287 | .22337 | .12800 | .02698 | 100% |

Values are mean natural-log loss per measure. M2 in this table trains on
both classes. [Summing the gain](results/sums.csv) gives 51.585 of 56.365
log units on joint resolutions. A smoothed rate by class recovers 27.370 of
the 56.365 units. M2 gains the remaining 28.994 relative to that comparator.
This is an accounting identity. Neither share isolates a causal effect of
measure class or final voting support.

## Bills only, including training

The [design](design.md) fixes the contrasts. Beginning with 108–110 for
training, predict one whole Congress at a time, then extend the training
set by one Congress. M1 retains structural and vote-recording predictors.
M2 adds the two support signals. The baseline adds one half each to the
counts of vetoes and nonvetoes in earlier bills. A negative difference
favors the refit. The last column omits one measure at a time from scoring,
holding each fit fixed.

| Congress | Vetoes / bills | M2 log loss | Difference | Range dropping one bill |
|---|---:|---:|---:|---:|
| 111 | 1 / 367 | .02540 | +.00356 | −.00813 to +.00359 |
| 112 | 0 / 272 | .02926 | +.02156 | +.01724 to +.02166 |
| 113 | 0 / 282 | .00292 | −.00375 | −.00428 to −.00374 |
| 114 | 5 / 330 | .05481 | −.02889 | −.03515 to −.01432 |
| 115 | 0 / 417 | .00168 | −.00535 | −.00544 to −.00534 |
| 116 | 2 / 334 | .03290 | −.00371 | −.00732 to +.00160 |
| 117 | 0 / 358 | .00136 | −.00469 | −.00484 to −.00469 |
| 118 | 1 / 270 | .00963 | −.01513 | −.01632 to −.00225 |

Across 2,630 bills the [equal-Congress comparison](results/mean-metrics.csv)
is .019745 against .024295, a difference of −.004550. Omitting each test
period in turn gives −.008280 to −.001074. Weighting measures equally
gives −.004812. Adding one to each class count instead gives −.004654
with equal period weights. The difference from the structural refit is
−.005019. Using all measures in training then scoring bills alone improves
on the bill-only fit by .000905. The two class models train on different
samples and need not have the same coefficients.

The [six periods outside the original tests](results/contrasts.csv) yield
a smaller difference of −.002927. Its omission range crosses zero
(−.007824 to +.002265). These ranges are sensitivities to period composition.
The training sets overlap and all periods were already exposed.

Two further reversals matter. On ordinary bills, equal-period **Brier**
loss rises from .003450 to .004112. Log loss heavily penalizes assigning
almost no probability to an actual veto. Squared error also makes large
false positives consequential. Among [individual forecasts](results/forecasts.csv)
the refit assigned .699 to H.R. 3055 in the 116th and .699 to H.R. 3078
in the 112th. Both became law without a veto. In the other class, the
joint-resolution-only refit cannot train for the 111th because there
were no earlier positive events. Its 114th loss is 5.441 per measure.
A successful aggregate comparison gives little protection against this
instability. The [full scores](results/scores.csv) retain event and
nonevent losses, calibration, the missing fits and all zero-event tests.

## Source and literature checks

The [47 Senate entries](senate.csv) match the veto identifiers in the
4,208-row frozen panel, including six overrides. Four lists cover
[Bush](https://www.senate.gov/legislative/vetoes/BushGW.htm),
[Obama](https://www.senate.gov/legislative/vetoes/ObamaBH.htm),
[Trump's first term](https://www.senate.gov/legislative/vetoes/TrumpDJ.htm)
and [Biden](https://www.senate.gov/legislative/vetoes/BidenJR.htm).
This checks positive IDs, not the universe of negative cases. The panel
uses clearance for the White House as its presentment proxy on 1,024
measures. It flags six disputed return/pocket classifications and keeps
both January 19 and 20, 2016 for S.J.Res. 22. The binary comparison uses
neither disputed mechanism nor exact veto day.

Search conducted December 27, 2026 (US Eastern). Queries included
“presidential veto individual bills roll calls”, “veto-proof majorities
legislative procedures”, and “Gilmour bargaining failure”. Following the
discussion of bargaining in the later study back to its cited test, and
the earlier bill-level work forward to legislative procedures, highlights
three distinct comparisons.

| Source and scope | Method and finding | Remaining question |
|---|---|---|
| [Gilmour (2002)](https://doi.org/10.1111/1468-2508.00124), nine divided Congresses | A logistic model of contested legislation finds institutional and president-specific differences. The [source](https://jbgilm.people.wm.edu/jop.pdf) screens for at least 10% opposition in either chamber. | Can signals travel to subsequent periods including measures without a recorded division? |
| [Gilmour (2011)](https://doi.org/10.1111/j.1741-5705.2011.03882.x), vetoed measures | Compares expectations at final passage with competing bargaining accounts. Many vetoes were anticipated. | A predictable veto can be compatible with legislators pursuing publicity. Predictability cannot identify their intent. |
| [Fowler and Marshall (2017)](https://doi.org/10.1177/1065912917692040), 3,407 nontrivial bills, 1981–2008 | Links procedures, coalition size and executive decisions. Some bills with large majorities were vetoed. | Does the time-ordered score survive case-mix changes and a rate forecast by class? |

## Reproduction

Run from the repository root using Python 3.11 or later. The scripts
use the standard library. The first verifies six [input hashes](transport.py)
and refits. The second recomputes scores and checks splits, classes, event
IDs and the decomposition without importing the estimator.

```sh
V=papers/empirical-validation/veto-transport
python3 "$V/transport.py"
python3 "$V/check.py"
```

For the optional live Senate comparison add `--pages DIR` to the second
command with the four linked HTML files under their original basenames.
The comparison checks displayed labels against link subjects and reports
whether page bytes match. Older source snapshots and the original
acceptance decision remain unchanged.
