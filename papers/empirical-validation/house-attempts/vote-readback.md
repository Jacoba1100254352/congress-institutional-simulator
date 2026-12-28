# Checking the paired votes

This documentary check follows the retrospective scores, the eight text
comparisons and inspection of all published totals. It adds no forecast,
predictor, causal estimator or new threshold for a successful study.
The large gain on H.R. 1629 and the loss of support on H.R. 9495 are
already known. The paired individual votes have not yet been tabulated.

For each of the 23 failed passage decisions, compare recorded yeas to
nays and twice nays. Retain the actual thresholds and results. For the
eight returns, check the second roll by the same arithmetic. Partition
all Clerk person identifiers on either roll by yea, nay or no binary
vote. Retain absent-from-roster, present and not voting separately in
the full table. Require exact agreement with both sets of aggregate
totals. Summarize direct switches, net changes in yes due to entry and
exit, and whether the normalized floor texts match. Use complete paired
rolls and preserve the bill as the observation unit. The exercise says
what a fixed tally would satisfy and which recorded positions differ.
A fixed tally does not identify the votes under another procedure.

The source is the checked clerk XML member collection included in the
official-input companion. Distribute aggregate transitions without
individual member profiles. This last comparison is limited to the
existing failure and return cases. No party, district or motive coding
will be inferred.

## Results

Sixteen of 19 defeated suspension motions had more yeas than nays,
including all eight bills brought back. Just one second tally would meet
two thirds. The [failed votes](corrected/defeat-tallies.csv) also contain
four defeated majority questions. None of those four returned.

| H.R. (Congress) | Clerk rolls | Yeas | No to yes | Yes to no | Other net yes | Text |
|---|---|---:|---:|---:|---:|---|
| 549 (116) | 2019 498, 514 | 268 to 272 | 4 | 2 | +2 | Match |
| 239 (117) | 2021 160, 184 | 240 to 245 | 5 | 1 | +1 | Match |
| 1443 (117) | 2021 162, 182 | 248 to 252 | 2 | 0 | +2 | Match |
| 1629 (117) | 2021 134, 150 | 250 to 402 | 145 | 0 | +7 | Match |
| 2116 (117) | 2022 48, 82 | 235 to 235 | 0 | 1 | +1 | Match |
| 6531 (117) | 2022 163, 211 | 262 to 258 | 2 | 12 | +6 | Changed |
| 6538 (117) | 2022 289, 307 | 259 to 260 | 3 | 4 | +2 | Match |
| 9495 (118) | 2024 458, 477 | 256 to 219 | 0 | 34 | −3 | Changed |

Each row obeys the identity Δyeas = switches to yes − switches to no +
net entry into the yes column from outside binary voting. Other net yes
includes changes in who appeared on the two rosters. On H.R. 9495 eleven
people entered the yes column from outside binary voting and fourteen
left it that way. The [paired totals](corrected/return-ballots.csv)
link to both Clerk records, the [full matrices](data/paired-votes.csv)
retain all 25 cells for each pair and the [reading file](corrected/reading.csv)
identifies each text comparison. A match uses the specified normalization.

The largest gain (H.R. 1629) occurred with matching text. Both returns
with observed text changes lost yes votes. The eight cases were selected
by floor decisions, so these contrasts identify no effect of text or rules
on voters' choices.
