# When House bills return to the floor

**Decision, December 28, 2026.** Write the measurement article. Of 42
bills with both route labels, just seven received both kinds of passage
attempt. An eighth such bill was absent from that set. A simple action
code nevertheless recovered all 1,797 bills with decided suspension
passage. The choice of unit determines which approach suffices.

| Document | Editable | Read online or offline | Print |
|---|---|---|---|
| Article | [Markdown](paper/when-bills-return.md) | [HTML](paper/when-bills-return.html) | [PDF](paper/when-bills-return.pdf) |
| Evidence supplement | [Markdown](paper/evidence.md) | [HTML](paper/evidence.html) | [PDF](paper/evidence.pdf) |
| Source audit | [Claims and uncertainties](claims.md) | [Reading file](corrected/reading.csv) | [Variable definitions](dictionary.md) |

**Retrospective finding.** The sequential model improved slightly on
the previous-Congress first-route shares in development and lost on
the exposed 118th comparison, 0.06096 versus 0.04708 in total variation.
That comparison and the error in route membership justify a distinct
article. They establish neither prospective validity nor an effect of
the House rules on a given bill.

**Paired experiment.** In the reference generator, adding a two-thirds
first threshold and automatic majority retry changed 397 passage outcomes
among 4,800 submissions, with a net change of −3. Reusing first-vote
shocks gave the original winners exactly. [Trial design and estimands](trial-lock.md)
specify these interventions. They leave the original simulator, the
framework campaign and other projects' legislative inputs unchanged.

## Reading order

1. For replication use [the build and source guide](reproduction.md).
   The analytical default is offline. Publication verification also
   runs `make paper-check` in this directory.
2. For units, start with [the protocol](../house-floor-attempt-study-protocol.md),
   [the sample](pilot.md), [coding rules](coding-lock.md) and the
   [Record correction](record-extension.md). See the [33 same-day cases](same-day-findings.md)
   for the distinction between a floor discharge and prior committee action.
   The scored first version
   remains in `results/`. The article uses `corrected/`.
3. For agreement and uncertainty see [the comparison with CRS](suspension-check.md),
   [membership](measurement.md), [texts](text-findings.md),
   [amendment votes](amendment-findings.md) and [paired votes](vote-readback.md).
4. For scope see [literature and contrary evidence](literature.md) and
   [the exposure audit and conditional test](prospective-v1.md).

## Status and overlap

The framework article introduces controlled institutional comparisons
and reports the original House failure. The present study repeats that
test as a frozen benchmark. It contributes the event histories,
documentary comparisons, retrospective stage model and a separate
three-switch experiment. Its empirical outcome is House passage,
not enactment, cross-chamber bargaining or policy welfare.

OpenAI Codex assisted in extraction, programming, analysis, source
comparison, figure and text production and replication. Independent
document streams and distinct programs supply cross-checks. There is
no second human coder or independent human review in these materials.
Before external submission, confirm the author record and declarations,
clear overlap with any prior submission, check the selected venue and
reuse terms, and obtain author approval. The draft does not name a
target venue. No license is assigned by this study.
