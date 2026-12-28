# Breakout Work Sequence

## Decisions after replication, 28 December 2026

| Work | Decision | Evidence that matters |
|---|---|---|
| [Framework](../../paper/README.md) | Keep the lead article separate for author review. Resolve the [earlier submission record](framework-revision-record.md) before choosing a route. | In 13 of 27 cases, harm per submission rises despite lower harm per enactment. The original House route test still fails. |
| [House procedure](../empirical-validation/house-attempts/README.md) | Draft the measurement article and retain the negative forecasting test. | Seven of 42 mixed labels identify both types of passage attempt. One further bill had both attempts. The prior Congress predicts first routes better in the exposed 118th. |
| [Joint tactics](../robustness-failure-modes/portfolio-sensitivity/README.md) | Retain a technical supplement. | Only eight of 192 settings have positive excess in both panels after simultaneous interval checks. The reference sign depends on case selection and the price of work. |
| [Veto transport](../empirical-validation/veto-transport/README.md) | Retain a diagnostic. | Joint resolutions account for 91.5% of the original 118th log-loss gain. In bills alone, average log loss and Brier score point in different directions. |

The stage files preserve earlier planning questions. The linked study
records give the operative decisions. See the [replication guide](replication/README.md)
for the separate builds and [legislative input comparison](campaign-impact.md)
for the three v21 vintages. The normative, general political-science,
chamber and software manuscripts remain deferred under their own criteria.

## Recommended Order

1. `stage-01-acm-ci-framework-freeze.md`: finish and freeze the ACM CI framework paper and artifact package.
2. `stage-02-empirical-validation-roadmap.md`: build the empirical-validation/data roadmap that supports later papers.
3. `stage-03-robustness-failure-modes.md`: implement adversary experiments and then draft the robustness/failure-mode paper if evidence is strong enough.
4. `stage-04-political-science-simulation.md`: defer the political-science simulation paper until validation and fairness controls are stronger.
5. `stage-05-chamber-structure.md`: defer the chamber-structure paper until expanded chamber scenarios and representation diagnostics are ready.
6. `stage-06-software-artifact.md`: consider a software/artifact paper only after clean reproducibility and packaging audit.
7. `stage-07-normative-institutional-design.md`: do not draft a normative institutional-design paper until empirical and robustness evidence is stronger.

## Duplication Control

- The ACM CI paper owns the framework contribution.
- The empirical-validation work owns data boundaries and validation design.
- The robustness paper owns adversarial failure modes.
- The political-science paper owns institutional hypotheses only after validation and fairness controls improve.
- The chamber paper owns representation architecture only after chamber-specific diagnostics improve.
- The software paper owns packaging, reproducibility, and reuse, not scientific mechanism rankings.
- The normative paper is blocked until the project can support stronger claims.

## Existing Candidate Folders

- `papers/empirical-validation/`
- `papers/robustness-failure-modes/`
- `papers/political-science-simulation/`
- `papers/chamber-structure/`
- `papers/software-artifact/`

Use the stage files here as the execution order and the candidate folders as the paper-specific workspaces.
