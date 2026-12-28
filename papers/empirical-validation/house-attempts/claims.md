# Claim-to-source table

Numbers refer to the [article](paper/when-bills-return.md) and
[its supplement](paper/evidence.md). Rates and errors use fractions
unless a percentage or percentage point is specified. A historical
count is conditional on the sources, definitions and Congress.
The variation across two historical transitions cannot support an
election-to-election confidence interval.

## Observation

| Claim and unit | Evidence | Uncertainty or alternative |
|---|---|---|
| Sampling. 20 original bills, 12 mixed, 26 additional mixed, two external fixtures | [Pilot roster](../../../reports/house-floor-attempt-pilot-sample.csv), [review keys](data/review-keys.csv), [question locators](data/mixed-sources.csv) | Selected strata. Four negatives and eight held back [rechecked separately](results/negative-checks.csv). No population estimate from the pilot. |
| Table 1, S1–S3. 29,335 H.R. introductions, 2,177 with direct access, 2,361 passage rows, 2,156 passed | [Six input hashes](data/archive-pins.csv), [transitions](corrected/transitions.csv), [daily inventory](data/coverage/issue-inventory.csv), [bill outcomes](corrected/bill-outcomes.jsonl.gz) | Adding the [morning-hour request](measurement.md#morning-hour-debate) tests a false positive. Five open questions could add five passages. See [bounds](corrected/bounds.csv). |
| S1. 1,276 daily issues, 52,406 distinct printed H numbers across six volumes | [Volume counts](data/coverage/volumes.csv), [page gaps](data/coverage/pagination.csv), [reverse leads](data/coverage/lead-index.jsonl.gz), [outside windows](data/coverage/outside-windows.csv) | [Six printed identifier conflicts](data/coverage/identifier-conflicts.csv). Complete issue and page accounting cannot measure shared omissions. |
| S2. 1,367 mapped recorded questions and 1,126 unrecorded direct dispositions | [Clerk XML hashes](data/clerk-index.csv), [subject crosswalk](results/roll-crosswalk.csv), [comparison index](results/index-comparison.csv), [printed unrecorded decisions](data/unrecorded-checks.csv) | Count a collective roll once. The weekly posting and order vote alone cannot establish a bill tally. |
| S3. 17 collective rolls, 191 items, 172 H.R. passage items. Nine deemed effects and two completion summaries | [Group members](data/bundle-members.csv), [orders](data/adopted-orders.jsonl.gz), [division clauses](data/division-clauses.csv), [reading file](corrected/reading.csv) | Shared tallies have no individual-bill interpretation. Retain a carrier-inclusive sensitivity. |
| S4. 97 floor-first bills in the old 1,176 development co-occurrences | [First dates and later visits](corrected/chronology-by-bill.csv), [counts](corrected/chronology.csv), [raw clocks](data/committee-clocks.csv) | Nine later visits among 97. With the extra withdrawal, dates and times put 1,057–1,089 of 1,177 in order in development and 585–586 of 600 in the 118th. |
| S4 follow-up. Proceedings order 28 of 33 ties | [Decisions and locators](data/coverage/same-day-anchors.csv), [rule](same-day-design.md), [source audit](same-day-findings.md) | 1,084–1,089 in development and 586 in the 118th. The House discharged committees in all 28. Four earlier committee votes do not time the reports. Five unresolved. |

## Agreement and returns

| Claim and unit | Evidence | Uncertainty or alternative |
|---|---|---|
| Tables 2–3. 42 original mixed, 28 direct mixed, 14 in common, eight on passage | [Set comparisons](corrected/membership-counts.csv), [all changed or mixed bills](corrected/membership.csv), [resolution phrases](corrected/rule-phrases.csv) | The four original and four direct 118th labels share three bills. [Grant differences](results/grant-audit.csv) include missing and unused grants. |
| H30300 retrieves all 1,797 decided suspension bills | [CRS reports and hashes](data/crs-totals.csv), [comparison](corrected/report-comparison.csv), [Record withdrawal locators](data/coverage/withdrawals.csv), [Journal](data/coverage/journal-checks.csv) | Omits the undecided H.R. 978 and seven only using suspension on subsequent business. Overlap with CRS source data. |
| Table 4, S6. 19 suspension and four majority defeats, eight returns, six primary matches, seven returns short of two thirds | [Failure and risk dates](results/failures.csv), [tallies](corrected/defeat-tallies.csv), [first seven texts](data/retry-text.csv), [additional return](data/additional-retry.csv) | Selection on defeat and return. A fixed vote test is arithmetic. Text normalization omits punctuation. |
| Eight ballot pairs. H.R. 9495 loses 34 yeas to switches and three net to participation | [Member transitions](data/paired-votes.csv), [Clerk links and totals](corrected/return-ballots.csv) | Five response states. Identities matched within each pair. No causal interpretation of a switch. |
| S5. Of 1,778 successful suspension bills, 1,476 primary matches, 191 additional secondary matches and 111 residuals | [Text comparisons](corrected/text-comparisons.csv), [locators and hashes](corrected/printing-locators.csv), [earlier editions](corrected/earlier-editions.csv) | Neither matching alone nor a residual determines legal identity. Targeted [posting checks](corrected/posted-comparisons.csv) do not identify population conflict rates. |
| S7. 2,433 amendment entries, 1,082 final and four earlier recorded questions | [Role](corrected/amendment-roles.csv), [votes](corrected/amendment-rolls.csv), [fresh decisions](data/de-novo.csv), [number test](corrected/local-number-test.csv) | Two missing clocks and three outside the window. On 1,082 final votes, local numbers alone give 156 wrong links, 79 reversing the inferred result. |

## Prediction and simulation

| Claim and unit | Evidence | Uncertainty or alternative |
|---|---|---|
| Tables 5–6, S8. Historical TV 0.11047 against 0.100, 0.11195 after one chamber correction | [Original selection](../../../reports/house-agenda-control-calibration-candidates.csv), [four tests](../../../reports/house-agenda-control-calibration-metrics.csv), [Monte Carlo](../../../reports/house-agenda-control-calibration-monte-carlo.csv), [comparison](corrected/aggregate-errors.csv) | Thirty seeds, SD 0.02763 for per-seed TV. Full test scores the pooled distribution. Threshold chosen after the historical shift was visible. The selected suspension parameter is on a boundary. |
| Tables 5–6, S9. Sequential 0.06096 versus previous 0.04708 TV on 676 first attempts. One of 13 failed votes followed by a return | [Observed and predicted](corrected/observed-predicted.csv), [model cells](corrected/model-cells.csv), [two editions](corrected/changed-errors.csv), [specification](trial-lock.md) | One reassignment gives 0.05948–0.06244 versus 0.04560–0.04856. A single return is 1/13. The 117th ranking reverses. No prospective result. |
| Table 7. Of 4,800 proposals, 197 new winners and 200 displaced under T plus R | [Arms](results/trial-arms.csv), [pairwise changes](results/trial-all-pairs.csv), [common tallies](data/trial-votes.csv.gz) | Reusing shocks recovers the same winners. Under A alone, 932 passing in both arms have different text. |
| Figure 1, S10–S11. Threshold-by-return effect +22.13 percentage points | [Effects](results/trial-effects.csv), [seed values](results/trial-worlds.csv), [single switches](results/trial-switches.csv), [Java assignments](code/HouseProcedureTrial.java), [Python replay](code/paired.py) | Simultaneous 95% limits +20.30 to +23.95 across the seven reference contrasts. Resample 80 whole worlds 4,999 times. Generator checks reuse seeds. Simulation variation only. |

## Exposure record

The code history preserves the December 3 protocol, the pilot and expansion
(`0bde441`, `d89b87e`), the trial lock (`1477114`), the forecast implementation
(`6249c44`), first scores (`c2d1de8`), future-test seal (`37b45a5`) and
[the post-score extension](record-extension.md) leading to `7b30d8b`.
The packet has the source versions and byte hashes without the Git history.
The [prospective specification](prospective-v1.md) retains its first-edition
input. Related-work scope and access limits are in [the search log](literature.md).
