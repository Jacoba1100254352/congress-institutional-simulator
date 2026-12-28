# Evidence for the portfolio decision

Unless specified, paths denote files in both [A](results/A) and [B](results/B).
Each panel is a separate exercise under the same code and disjoint seed ranges.
All inferences are conditional on the model.

| Quantity and unit | Evidence and exact selection | Uncertainty or limit |
|---|---|---|
| 567,000 traces across A1–A8 and 162,000 bill-conditions for A9 | [A1–A8](results/fixed-denominators.csv), [A9](results/fixed-portfolios.csv), [source and output hashes](results/replication-identities.csv) | Exact counts from the two fixed runs. A1 uses 120 traces per world. Outcome definitions differ. |
| 2,626 vs 18,003 cases | A9 sum of joint-only and single-only events respectively across all 18 cells. [Reconstruction](code/verify_replication.py) | Exact counts. The 59,893 joint failures are a selected denominator. |
| 8 above, 148 below, 36 other paired settings | [All 192](results/comparison.csv), `agreement`, generated from `panels.csv` | 384 seed-based simultaneous intervals across A and B. 26 include zero in both. 10 classifications differ. |
| Magnitudes, binary events and tails | `panels.csv` filtered to `REFERENCE`, medium and 4. Compare `seeds.csv.gz` and all cell-specific ranges. | Means per 9,000 proposals. Only the primary mean excess has a simultaneous interval. Medians include zeros and worst values are sample maxima. |
| Harm, work and passage | Same setting, `PUBLIC_INPUT_HARM`, `groups.csv` and `panels.csv` | Harm per submission, with zero assigned on rejection. Each group denominator is its own synthetic count. No real incidence weights. |
| Capacity, targeting, allocation, information and institution | [Specifications](design.md), [study](code/PortfolioStudy.java), [adapter](code/prepare.py), `budget-changes.csv` | Compare one factor at a time. Higher budgets use different starts. The actor follows a fixed plan. |
| Parity and workload | `targeting.csv`, `burden.csv`, `burden-seeds.csv.gz` and [secondary design](secondary-design.md) | 36 diagnostic arms per panel, including repeated reference and no-cue arms. Prices are descriptive. Seed minima, maxima and standard deviations are reported. |
| Three unique paths | `reference-traces.jsonl.gz`, A medium at 4 for each portfolio. [Trace verification](code/check_panels.py) | Deliberate extreme examples selected from the 18 reference cells. Earlier serialized features are rounded. `exactExcess` retains the unrounded difference. |
| Correction failures, delay, loss and extra work | `rehearing.csv`, `review-seeds.csv.gz`, `review-cost.csv`. A3+A4 medium 4 at 240, A5+A6+A8 high 12 at 120 and 240. | 9,000 submissions and 150 queues per cell, with seed-specific changes. Paired counts compare only reheard cases. The paired loss per original uses all cases. Other horizons are retained. |
| Stream identities | `stream-hashes.csv` for individual generated files, [seed construction](code/run.py) and [score checks](code/check_panels.py) | Per-seed compressed stream hashes target the reference runtime. [Comparison](code/compare.py) also checks the burden and targeting tables. |

All inputs to the new panels are generated locally. No participant or
reviewer data enter them. The [literature log](literature.md) explains
the choice of comparators. Code and documentation were prepared with
AI assistance. The second calculations and source checks are automated
or AI-assisted checks. No independent human coding or author attestation
is recorded.
