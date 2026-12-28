# Replication at the framework checkpoint

The project contains two distinct Java source inventories. The entire
source tree hashes to `0bf8d443…abfd1f` at `6af7135` (173 files) and
`a32b27ff…2d211f` at `3ad9f94` (175 files). Nine paths differ, in
calibration, agenda, committee and reporting work. Both adversary drivers
are unchanged. The archived manifests remain in `reports/`.

On December 27, 2026 (local date), an isolated checkout at `3ad9f94`
ran both Java 21 targets with one worker each, reusing **zero of 30
checkpoints for each target**. The new [A1–A8](data/replay-a1-a8.json)
and [A9](data/replay-a9.json) manifests differ from the old ones only in
the Java tree hash. All six seed tables, aggregate tables and Markdown
summaries matched byte for byte. [Exact identities](results/replication-identities.csv)
include the scripts, driver, aggregate source hashes and products. Use a
disposable checkout to repeat the Make runs since they write the manifests.

## Units

* A1–A8 provide 57 cells × 30 seed estimates. A1 generates **120** bills
  per world (`cloneDecoyWorldSpec` doubles the argument), with 60 for
  each other family. The result is 108,000 A1 and 459,000 other trace
  rows. Count one `attackSuccessRate` row per seed and cell, never all
  28,800 metric rows. The 338,274 events sum different success definitions.
  [By-family denominators](results/fixed-denominators.csv) support
  separate comparisons.
* A9 provides 3 portfolios × 2 information settings × 3 budgets ×
  30 seeds × 5 worlds × 60 cases, or 162,000 bill-condition comparisons.
  Each of 18 cells contains 9,000. Worlds recur across the six settings
  for a portfolio. The 30 base seeds are the replication units.
* On **2,626** comparisons (1.62%) the mixture met its portfolio-specific
  failure definition while every full-budget single missed. On **18,003**
  the reverse held. On 57,267 both failed and on 84,104 neither failed.
  The 162,000 denominator includes all comparisons. Conditioning on a
  mixture failure would instead use 59,893. The pooled counts describe
  this design only.
* Mean excess over the per-case maximum full-budget single was positive
  in one cell. With medium information and budget four for joint public
  input and harm claims, it was +0.003689, positive for 27 seeds. This
  exposed cell motivates the follow-up. The opposite sign appears at
  high information and in both larger budgets under each information
  setting. [All cells](results/fixed-portfolios.csv) include both sides
  of the failure comparison.

## Checks on interpretation

The original `positiveInteractionCount` and
`mixedDominatesStrongestSingleCount` both count differences **over
0.010**, including neither zero nor smaller positive differences. They
are aliases. Excess over the sum of the allocated-budget components has
a different reference. Each degradation is clipped below at zero, and
the strongest single is selected separately for every proposal with
hindsight. A mixture can have unique failures even when its mean loss is
smaller than this maximum.

A9's selection case can count changed bill attributes, whereas its two
other portfolios require particular changes in enactment. Original
recovery indicators record an opportunity for review or queue clearing.
They cannot show a later corrected decision. The sensitivity study keeps
these outcomes distinct.

From the project root the original targets are

```sh
A9_REPLICATION_WORKERS=1 A1_A8_REPLICATION_WORKERS=1 \
  make adversarial-replication-a9 adversarial-replication-a1-a8
```

In a checkout with both Git objects, `python3 code/verify_replication.py --git`
from this directory also verifies both historical source inventories.
Without `--git` it checks the legacy seal and recomputes the replay
source hash from local files. The input manifests are preserved separately.
