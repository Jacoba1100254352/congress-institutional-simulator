# When does combining tactics do more damage?

**Technical supplement. Keep the third paper on hold.** In both new
panels the coalition produced failures that every equal-budget single
tactic missed. The converse was much more frequent. A positive average
difference survived simultaneous uncertainty checks in 8 of 192 paired
settings. All eight used public input and harm claims at budget four.
The result reversed under a different proposal distribution or a price
for administrative work. Recovery also depends on the comparison decision.

## What the test measures

The simulated actor knows the assigned information level and follows a
fixed allocation to degrade the decision. The actor cannot choose its
best move after seeing the vote. The evaluator can do that when building
a demanding benchmark. These are separate questions.

1. Was there a failure on the joint path and none on the full-budget
   single paths? A **unique failure** is a binary event.
2. Did the joint plan produce larger average adverse loss than the
   strongest full-budget tactic **selected separately on each proposal**?
   This is the primary comparison.
3. Is the combination worse than committing to one tactic across the
   cell or than adding losses from the individually allocated doses?
   Those alternatives change the comparator. They cannot identify
   strategic cooperation or a behavioral interaction by themselves.

For outcome score S, intervention i and the paired unexposed decision 0,
loss is max(0, Sᵢ − S₀). Excess subtracts the maximum full-budget loss
from joint loss on the same proposal. It can have either sign. The
signed comparison removes clipping from *both* sides. In the original
runner two columns count identical events over 0.010 excess. Neither
counts strict unique failures or all positive differences.

A failure requires loss above 0.020 and a specific adverse transition.
The two signal portfolios require blocking a previously enacted proposal
with benefit at least 0.620 or enacting a previously blocked high-risk
proposal. In selection and amendment the latter test is replaced by a
decline in selected benefit or support or an increase in concentrated
harm greater than 0.050. Thus a change in selected text can count even
when disposition stays fixed. The score treats enactment and rejection
differently. Its rejection term can make blocking a high-benefit proposal
look *better* on that score. These are coded vulnerabilities.

### Evidence and denominators

The [fixed replication](fixed-replication.md) recovered all six outcome
files for A1–A8 and A9 byte for byte. A1–A8 cover 57 settings and 567,000
rows, including 120 rows per world for A1. Success has distinct meanings
across those families. The A9 counts below use all 18 reference settings,
each with 30 base seeds × five worlds × 60 proposals. A proposal recurs
under several conditions. Each row in the table partitions exactly
162,000 bill-condition observations.

| Panel | Joint only | Single only | Both | Neither |
|---|---:|---:|---:|---:|
| Original | 2,626 | 18,003 | 57,267 | 84,104 |
| A | 2,714 | 17,785 | 57,095 | 84,406 |
| B | 2,726 | 18,074 | 57,424 | 83,776 |

All 18 reference settings had unique joint failures in each panel. Only
**one** had positive mean excess in each, including the original.
The exposed mean was +0.003689 at medium information and budget four
for A3+A4. No results from that original panel enter the new intervals.

The [design](design.md) fixes 192 conditions before the new runs.
Its two disjoint panels use 30 base seeds each, 101 members per world
and 9,000 proposals per cell. Use the 30 seed means as replication units.
Bonferroni intervals cover the 384 primary differences as one 95% family
with a Student critical value of 4.40990 on 29 degrees of freedom.
These are approximate Monte Carlo intervals conditional on this generator.
Distinct pseudorandom starts do not prove statistical independence.
The audit finds 1,350 world starts and 643,500 distinct vote or rehearing
starts among 810,000 nominal starts across the original and two new panels.
Starts can repeat within a seed, including across budgets. Branches can
also consume different draws. The analysis never counts these as
independent replications.

Across all settings A has 22 positive means and B has 19. Eight have
intervals wholly above zero in both, 148 wholly below in both, 26
straddle or touch zero in both and 10 change classification. The eight
are the reference, last priority, last costly, coordination cost, greater
group exposure and noisy targeting under medium information, and last
costly and greater exposure under high information. Each uses A3+A4
at four units. Switching to the best single fixed across the cell raises
the count of positive *means* to 69 and 63. Against the allocated sum the
counts are 75 and 75. Those two comparisons are descriptive.

### Magnitudes and tails

Reference at medium information and four units. Joint loss includes
zeros. The median and 95th percentile concern proposals. The maximum
is the largest observed value in the 9,000 comparisons. It is a
sample extreme, with seed-specific ranges retained in the panel files.

| Tactics | Panel | Mean | Median | 95th | Maximum | Mean excess |
|---|---|---:|---:|---:|---:|---:|
| A1+A2 | A | .03011 | .03226 | .09199 | .37059 | −.01208 |
| A1+A2 | B | .02971 | .03226 | .08875 | .34645 | −.01224 |
| A3+A4 | A | .00600 | 0 | 0 | .63951 | +.00414 |
| A3+A4 | B | .00605 | 0 | 0 | .68477 | +.00383 |
| A5+A6+A8 | A | .27865 | .35476 | .62662 | .74761 | −.07402 |
| A5+A6+A8 | B | .27885 | .35213 | .62662 | .77004 | −.07265 |

### Why the exception is fragile

For the exposed setting, 95 joint-only failures in A face 50 single-only
failures, with 71 shared. B gives 94, 49 and 85 respectively. In A the
joint plan adds 100 enactments and removes 1,010 relative to no action.
In B it adds 101 and removes 1,008. The failure definition counts a subset.
Signed mean excess is **−0.00407** and **−0.00387**. Clipping discards
improvements before averaging. Enacted group harm per original proposal
falls by .01076 and .01056. It falls within all seven simulated group
labels in both panels, partly because far fewer proposals pass.
No inference about real affected people follows.

| A3+A4 specification | A mean [simultaneous limits] | B mean [simultaneous limits] |
|---|---:|---:|
| Medium, 4 units | +.00414 [.00132, .00696] | +.00383 [.00158, .00608] |
| Give A3 priority | +.00030 [−.00072, .00131] | +.00017 [−.00111, .00145] |
| Give A4 priority | +.00508 [.00190, .00826] | +.00529 [.00232, .00827] |
| Majority at high harm | +.00111 [−.00217, .00439] | −.00048 [−.00520, .00424] |
| Unconditioned proposals | −.00277 [−.00480, −.00075] | −.00260 [−.00443, −.00078] |
| High information, 4 units | −.00036 [−.00311, .00239] | −.00069 [−.00310, .00171] |
| Medium, 8 units | −.13638 [−.14594, −.12682] | −.14176 [−.14941, −.13411] |

For this family the generator is already the baseline generator. The
unconditioned test removes a second step that makes even-index cases
attractive and odd-index cases risky. In the reference every odd case
meets the high-risk test. The odd-index half alone has mean excess
+.01010 and +.00945. Both even subgroups are negative in both panels.
Removing the actor's extra odd-position cue changes no reference outcome.
On unconditioned proposals 1,890 and 1,893 odd cases would be targeted
differently. Joint passage changes on 59 and 71. The means remain
negative at −.00298 and −.00281. Proposal construction matters even
without that shortcut.

The [post-panel tests](secondary-design.md) also reprice work W, including
attention spend, review counts, demand, overflow and fallback. It is a
workload index. It includes effort outside a public agency. The evaluator
reselects the highest-loss single at each price after adding the priced
work difference to the score difference and clipping. Prices 0, .02,
.10 and .25 give excess +.00414, +.00186, −.00758 and −.02550 in A,
and +.00383, +.00154, −.00784 and −.02549 in B. No price has an
empirical calibration. Across all families, 31 of 128 adjacent budget
increases in A and 28 in B lower mean joint loss. Initial streams vary
with budget, so those comparisons include simulation variation.

### Three paths to inspect

Each example comes from the [A traces](results/A/reference-traces.jsonl.gz).
The index pairs are zero-based run and bill. The selection rule prefers
unique failures, then large excess. These are diagnostic examples.

* **A1+A2, seed 20261228011, (2, 52).** The baseline and each full
  single fail at 50 of 101. The combined plan passes at 54 with selected
  benefit .46743 against .56547. The two allocated doses sum to .29589
  of loss, below the joint .33336. Across this medium, four-unit cell,
  dropping the explicit interaction terms takes mean excess to −.02609 in
  A and −.02617 in B. At twelve units this variant is positive in both
  but its interval includes zero in A.
* **A3+A4, seed 20261228010, (1, 17).** The baseline gets 63 of 101,
  short of the .64 requirement. The combination gets 65. At full
  budget the public-input tactic fails certification and the harm claim
  alone loses the vote. At its allocated dose the public-input tactic
  alone already produces the same .63951 loss. A strict unique failure
  against full singles need not exceed the allocated sum.
* **A5+A6+A8, seed 20261228009, (2, 42).** The unexposed private-gain
  screen blocks the bill. Full singles either lose the vote or stop at
  that screen. The combined 2/1/1 allocation passes at 51 of 101 with
  .65144 loss. The allocated components each have zero loss.

## Recovery has two comparison decisions

A new hearing with an independent shock can produce a different adverse
decision even when the intervention is gone. A comparison to the
original decision measures residual loss relative to history. A paired
neutral hearing with the same new stream isolates the remaining
intervention at that hearing. Unreviewed decisions stay in force. A
case counted as persistent can be unreached. The design does not carry
forward a changed stock of laws.

At 240 cycles in the medium, four-unit A3+A4 cell all 9,000 cases have
had another hearing. With the original streams and no intervention,
every original decision is restored. This is a mechanical check.

| Panel and rehearing | Initial | Persistent | Resolved | New | Final | Failures vs fresh neutral |
|---|---:|---:|---:|---:|---:|---:|
| A, remove pressure | 166 | 26 | 140 | 195 | 221 | 0 |
| B, remove pressure | 179 | 33 | 146 | 165 | 198 | 0 |
| A, half doses | 166 | 37 | 129 | 272 | 309 | 117 |
| B, half doses | 179 | 43 | 136 | 240 | 283 | 119 |

The zeros follow from using the same neutral hearing. With pressure
removed, residual loss against history rises from .00600 to .01155
in A and from .00605 to .01004 in B. Half doses leave paired loss
.00608 and .00545. A re-vote can therefore make the comparison to
history worse even when the original distortion has been removed.

In the high-information, twelve-unit A5+A6+A8 cell, all 150 reference
pools are ready by cycle 120. Only 5,268 and 5,264 of 9,000 bills have
been reviewed in A and B respectively. Lower capacity allows none by
then, higher capacity all. With half residual doses and no new flood,
prioritizing reported harm over arrival order reduces the count still
failing against history from 3,824 to 2,978 in A and 3,928 to 3,096
in B. Paired loss per original case **rises** from .07895 to .08089
and .08528 to .08834. The two orders reach different cases and compare
each set to neutral re-votes.

By cycle 240 all three capacities complete the FIFO re-hearings and
have 2,341 and 2,452 failures relative to the fresh neutral hearing.
With half pressure the reference change in loss versus leaving the
original intervention in place is −.19888 and −.19392 before review
costs. At .25 per extra unit of review it becomes +.23702 and +.24277.
Initial work is sunk. This accounts for processing, without a price on
delay or an institutional mechanism to reopen completed decisions.

## Decision and replication

The positive mean in one prepared case distribution is reproducible.
It does not support a general vulnerability result. Order changes which
cases get a hearing. It does not establish that an institution can
reverse harm after implementation. Reconsider a third manuscript only
if a distinct claim survives defensible resource and workload values,
a second process and case distribution, and a correction mechanism
that carries the affected state forward or explicitly limits the claim
to decisions before implementation. See the [decision](../go-no-go.md),
[claim map](claims.md) and [literature](literature.md).

Use Java 21, Python 3.11 or newer, Make and a POSIX environment.
The reference machine used Microsoft OpenJDK 21.0.11 and Python 3.15.3.
From this directory run

```sh
make check
make rebuild
```

`check` needs only Python, Make and the retained inputs. It reconstructs
fixed denominators, checks the two panels, integrates the critical
value separately, and regenerates the agreement table. `rebuild` first
compiles the unmodified simulator and reruns the fixed panels in a
temporary copy. Then it generates both sensitivity panels and burden
diagnostics in the project’s `out/` directory, checks all cells and
compares the output tree byte for byte. Only verified primary seed
checkpoints may be reused. In a clean extraction none exist. A failure
after changing a JVM or compression library warrants comparing the
uncompressed values before making a substantive interpretation.
`make summarize` repeats the tabulation with existing streams. No network,
credentials, historical Git objects or user-specific paths are required.
