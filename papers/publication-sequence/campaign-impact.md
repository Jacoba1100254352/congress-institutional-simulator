# Legislative inputs for the companion projects

**This revision leaves every v21 campaign output unchanged.** The Java
simulator under `src/main`, the v21-paper run definition, the 223 columns,
the 1,702 case and scenario pairs, the published values and the campaign
manifest match the `3ad9f94` checkpoint. The manuscripts have changed.
A paper-text comparison and an input-data comparison answer different
questions.

The pilot, corrected histories, alternative thresholds and retry experiment
live outside the production campaign. So do the veto forecasts, additional
framework diagnostics and adversarial panels. Retain the legislative file
associated with each existing analysis. A change of input requires its own
comparison and a new run of the dependent analysis.

## Three files with the same name

All three are versions of `reports/simulation-campaign-v21-paper.csv`.
Match the bytes when identifying a source. The labels distinguish the
court fixture, the earlier baseline and the current frozen campaign.

| Version | Congress revision | Cases × scenarios | Fields | SHA-256 |
|---|---|---:|---:|---|
| Court | `b5cc540` | 34 × 35 | 179 | `554c92f6be3c1ccfc7b2635d6588b790101b6be1d50badc5b537b97c0851fcbe` |
| Baseline | `202d481` | 37 × 46 | 212 | `ec9cc17c99ccd290d0be4a9950a4699a31fd14e5dd0a3e99b838cc305157d707` |
| Frozen | `62bb85a` through `3ad9f94` and this revision | 37 × 46 | 223 | `cdffcf81b15e0f9edab40c11002d80492557ca05ac1904b20bf11c05d6941d20` |

* **Cumulative Government.** The September legislative lock matches the
  frozen version. All 212 earlier baseline fields agree at every key.
  The remaining 11 fields measure committee advancement, calendar priority
  and capacity, and floor procedure. Keep the embedded court comparison
  on its original vintage. The legislative manuscript at the lock predates
  the revised worked example.
* **U.S. Supreme Court.** The older file has a different weighted profile.
  Applying case weights to productivity gives 0.34286 there and 0.33008
  in the frozen file. Corresponding weighted minority harm is 0.10379
  and 0.10311.
* **Constitutional review.** The older file contributes 1,190 signals.
  The frozen file adds 512 keys. At the original keys, 725 minority-harm
  cells and 800 average-support cells change. The unweighted support
  average across the entire file moves from 0.60564 to 0.60297.

The last two comparisons describe pre-existing differences in inputs.
They estimate no effect on court decisions. Against the court version,
98 shared fields differ somewhere, 81 agree at all matched keys, and 44
are additional. A changed mix and changed values both affect file-wide
summaries.

## Verification

The [field comparison](campaign-fields.csv) counts exact string differences
at shared `caseKey` and `scenarioKey` pairs against the frozen version.
An absent field is marked separately. Numeric summaries use each row once,
with linearly interpolated inclusive deciles. The weighted examples above
use `sum(caseWeight × value) / sum(caseWeight)`. All inputs are in this
repository's history. From a checkout with those revisions available, run

```sh
python3 papers/publication-sequence/campaign_versions.py | cmp - papers/publication-sequence/campaign-fields.csv
```

The program first requires byte equality of the current campaign and
the December checkpoint. That test covers added rows, ordering, precision,
weights and every distribution used by downstream calculations.
