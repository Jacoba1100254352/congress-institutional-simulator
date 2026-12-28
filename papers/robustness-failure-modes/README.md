# Robustness and Failure-Mode Breakout

**Decision after the two additional panels**

Keep the [technical supplement](portfolio-sensitivity/README.md).
[The decision record](go-no-go.md) explains the remaining evidence gap.

Current decision: proceed with structured planning and adversary experiments; do not draft the manuscript yet.

This folder plans a separate paper on bounded adversarial failure modes in legislative collective-decision mechanisms. It is not a general mechanism-comparison paper and should not duplicate the ACM CI framework paper's reusable-framework contribution.

## Boundary

Use the ACM CI framework paper as fixed infrastructure. This breakout should study specified adversaries, not broad institutional design or reform rankings.

Avoid:

- giant mechanism catalogs;
- repeated caveat loops;
- design-space-search framing;
- default-enactment fixation;
- broad normative conclusions.

## Required Files

- `paper-plan.md`: scope, readiness, overlap controls, and repository structure.
- `adversary-model.md`: actor taxonomy, objectives, budgets, information levels, and success metrics.
- `experiment-plan.md`: required adversarial experiments and code/reporting tasks.
- `claims-ledger.md`: proposed claims, current support, gaps, and allowed wording.
- `figure-table-plan.md`: figure/table specifications and readiness.
- `validation-needs.md`: validation gaps and modeling weaknesses.
- `go-no-go.md`: proceed/defer decision gates.

Supporting files may include outlines or related-work notes, but they should not become a full manuscript until the go/no-go gate is satisfied.

## Current Evidence

The repository has useful pilot artifacts:

- `reports/simulation-manipulation-stress.csv`
- `reports/manipulation-stress-summary.md`
- `reports/simulation-ablation-analysis.csv`
- `reports/ablation-analysis-summary.md`
- `reports/adversary-catalog.csv`
- `reports/adversary-catalog.md`
- `reports/adversarial-stress-manifest.json`
- `reports/adversarial-stress-run-manifest.json`
- `reports/adversarial-stress-summary.csv`
- `reports/adversarial-stress-summary.md`
- `reports/adversarial-failure-traces.jsonl`
- `reports/adversarial-stress-a2-run-manifest.json`
- `reports/adversarial-stress-a2-summary.csv`
- `reports/adversarial-stress-a2-summary.md`
- `reports/adversarial-failure-traces-a2.jsonl`
- `reports/adversarial-stress-a3-run-manifest.json`
- `reports/adversarial-stress-a3-summary.csv`
- `reports/adversarial-stress-a3-summary.md`
- `reports/adversarial-failure-traces-a3.jsonl`
- `reports/adversarial-stress-a4-run-manifest.json`
- `reports/adversarial-stress-a4-summary.csv`
- `reports/adversarial-stress-a4-summary.md`
- `reports/adversarial-failure-traces-a4.jsonl`
- `reports/adversarial-stress-a5-run-manifest.json`
- `reports/adversarial-stress-a5-summary.csv`
- `reports/adversarial-stress-a5-summary.md`
- `reports/adversarial-failure-traces-a5.jsonl`
- `reports/adversarial-stress-a6-run-manifest.json`
- `reports/adversarial-stress-a6-summary.csv`
- `reports/adversarial-stress-a6-summary.md`
- `reports/adversarial-failure-traces-a6.jsonl`
- `reports/adversarial-stress-a7-run-manifest.json`
- `reports/adversarial-stress-a7-summary.csv`
- `reports/adversarial-stress-a7-summary.md`
- `reports/adversarial-failure-traces-a7.jsonl`
- `reports/adversarial-stress-a8-run-manifest.json`
- `reports/adversarial-stress-a8-summary.csv`
- `reports/adversarial-stress-a8-summary.md`
- `reports/adversarial-failure-traces-a8.jsonl`
- `reports/adversarial-replication-a1-a8-run-manifest.json`
- `reports/adversarial-replication-a1-a8-seed-metrics.csv`
- `reports/adversarial-replication-a1-a8-summary.csv`
- `reports/adversarial-replication-a1-a8-summary.md`
- `reports/adversarial-stress-a9-run-manifest.json`
- `reports/adversarial-stress-a9-summary.csv`
- `reports/adversarial-stress-a9-summary.md`
- `reports/adversarial-failure-traces-a9.jsonl`
- `reports/adversarial-replication-a9-run-manifest.json`
- `reports/adversarial-replication-a9-seed-results.csv`
- `reports/adversarial-replication-a9-summary.csv`
- `reports/adversarial-replication-a9-summary.md`
- `reports/adversarial-failure-trace-index.csv`
- `reports/adversarial-failure-trace-index.md`
- `reports/adversarial-pilot-cell-map.csv`
- `reports/adversarial-pilot-cell-map.md`

The adversary catalog and manifest define the first-wave A1-A9 actor schema in the simulator code, and the pilot cell map joins that schema to current aggregate stress evidence. The adversarial-stress summaries and JSONL traces provide bounded executable pilots for all nine entries, with budget/information cells, same-generated-world baseline pairing, attack success rates, and per-bill traces. A7 additionally reports queue saturation, overflow fallback, and post-attack recovery cycles. A8 preserves generated support and policy attributes as latent evaluation values, compares signal-reliant and constituent-verified paths, and reports same-case signal correction without invoking A3 objection or panel mechanisms. A9 implements the three planned mixed portfolios under exact joint budgets and compares each mixed case with full-budget and allocated-component single controls.

The A1-A8 replication report adds 30 fixed base seeds, five runs per seed, 57 cells, and 567,000 evaluated rows without persisting replication traces. It records 338,274 exact attack-success rows. That cross-family total is an audit count, not a pooled attack rate, because success definitions and evaluated-row units differ by adversary. Every A1-A6 cell and every A8 cell has success in at least 29 seeds; A7 has one medium-information, budget-1 cell with no binary successes. Primary-effect intervals are positive in every A1, A2, A4, A6, A7, and A8 cell, negative for the signed A3 distortion metric in every cell, and positive in five of six A5 cells while the low-information, budget-1 policy-yield interval crosses zero. Binary success and substantive degradation therefore remain separate reporting objects.

The A9 replication report adds 30 fixed base seeds, five runs per seed, 18 cells, and 162,000 evaluated rows without persisting replication traces. It records 2,626 strict mixed-only failures. Every cell contains at least one such case across the panel, but the seed-level 95 percent interval for mean interaction degradation is below zero in 16 cells, above zero in one, and crosses zero in one. Case-level mixed-only failure therefore does not imply that the mixed portfolio is more damaging on average than the strongest full-budget single attack. The follow-up isolates allocation, capacity, information, interaction, burden, targeting and review. Its sign reversals limit the interpretation of the fixed results.

## Coverage Check

The current plan covers the requested failure modes as planned experiments or bounded/deferred cases:

- clone/decoy alternatives: Experiment 1;
- agenda sequencing and poison-pill amendments: Experiment 2;
- astroturf objection windows and noisy/biased panels: Experiment 3;
- bad-faith harm claims: Experiment 4;
- proposal flooding: Experiment 5;
- lobbying camouflage and defensive lobbying: Experiment 6;
- public-support distortion: direct-signal cells in Experiment 3 and an implemented mixed portfolio in Experiment 8;
- administrative overload: Experiment 7;
- mixed attack portfolios: Experiment 8;
- strategic silence under burden-shifting rules: deferred boundary case after the first-wave experiments.

## Full Draft Rule

Use the [research criteria](go-no-go.md) before revisiting the manuscript.
