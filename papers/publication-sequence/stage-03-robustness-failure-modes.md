# Stage 3: Robustness and Failure-Mode Work

## Decision, 28 December 2026

Keep the [technical supplement](../robustness-failure-modes/portfolio-sensitivity/README.md).
The two new seed panels, workload comparison and re-hearings expose
reversals. The [decision criteria](../robustness-failure-modes/go-no-go.md)
still require a stable claim about vulnerability and substantive correction.

## Original planning criteria

Go for expansion beyond the fixed-specification A1-A9 seed panels. Conditional go for a full draft only after the remaining mechanism, parameter, correction, and validation gates are satisfied.

This is the cleanest independent technical breakout because it can focus on failure modes rather than validating real institutions or ranking reforms.

Primary workspace: `papers/robustness-failure-modes/`.

At planning, A1 through A8 had fixed-specification replication on 30 base
seeds covering 57 cells and 567,000 evaluated rows. A9 had a separate
30-seed panel covering 18 cells and 162,000 rows. It compared three
exact-budget portfolios with full and allocated single components.

## Repo Tasks

- Formalize adversary profiles with objective, information, budget, action set, and success criterion.
- Split ablation and manipulation outputs into separate, consistent-sign reports.
- Add worst-case reporting in addition to mean degradation.
- Add attack-budget sweeps and mechanism-specific attacks.
- Keep PAIR/AMT as one content-selection family in main reporting unless a stress case makes them diverge.
- Make every stress result synthetic and bounded; do not imply observed real-world attack rates.

## Experiments to Run

Current baseline:

```sh
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
make ablation-analysis
make manipulation-stress
make mechanism-diagnostics
make adversarial-replication-a1-a8
make adversarial-replication-a9
```

New experiment targets to implement:

```make
adversarial-stress
adversarial-replication-a1-a8
adversarial-replication-a9
attack-budget-sweep
worst-case-degradation-report
defense-cost-sweep
```

Attack families:

- Clone/decoy attacks against content selection.
- Poison-pill and sequencing attacks against amendment/tournament systems.
- Bad-faith harm claims against harm-protection rules.
- Astroturf/noise against objection and citizen-input paths.
- Proposal flooding against agenda systems.
- Lobbying camouflage against anti-capture screens.
- Routing overload against portfolio systems.
- Public-support distortion against signal-reliant and constituent-verification paths.
- Mixed fixed-budget portfolios across two to four A1-A8 attack actions.

## Figures and Tables to Generate

Required:

- Adversary model table.
- Attack library table.
- Attack-budget degradation curves.
- Mechanism failure-mode matrix.
- Worst-case degradation table.
- Defense cost-benefit plot.
- Ablation waterfall or component-removal table.

Appendix:

- Full ablation outputs from `reports/simulation-ablation-analysis.csv`.
- Full manipulation-stress outputs from `reports/simulation-manipulation-stress.csv`.
- Seed robustness for selected attack cases.

## Claims Ledger

| Claim | Support | Limitation | Status |
|---|---|---|---|
| Current repo has ablation, manipulation-stress, bounded A1-A9 explicit adversary pilots, and fixed-specification seed replication. | `reports/simulation-ablation-analysis.csv`, `reports/simulation-manipulation-stress.csv`, A1-A9 adversarial summaries/traces, and the A1-A8 and A9 replication summaries. | Current attacks cover bounded mechanism paths and are not externally validated. | Usable as bounded synthetic evidence only. |
| Failure modes differ by mechanism family. | Plausible from current stress categories and mechanism designs. | Needs budgeted attack sweeps and worst-case results. | Conditional. |
| Content-selection mechanisms can be attacked by clones/decoys. | Existing clone/decoy stress category. | Needs mechanism-specific attack success criteria. | Conditional. |
| Harm and objection systems can be overloaded by bad-faith use. | Current loose-harm and astroturf/noise probes. | Need false-positive and admin-burden sweeps. | Conditional. |
| A robustness paper can stand apart from the ACM framework paper. | Failure modes are a distinct technical object; A1-A9 provide bounded explicit examples and scalable checkpointed seed-replication paths. | Requires broader mechanisms and parameters, alternative A9 specifications, correction evidence, and validation before drafting. | Conditional. |

## Paper Outline

Draft only after the remaining go/no-go gates:

1. Introduction: average performance is not robustness.
2. Mechanism families and failure-mode theory.
3. Simulator and baseline stress probes.
4. Adversary model.
5. Attack-budget and worst-case experiment design.
6. Results by attack family.
7. Defensive modules and administrative cost.
8. Discussion: robust design hypotheses.
9. Limitations: synthetic bounded adversaries.
10. Conclusion.
