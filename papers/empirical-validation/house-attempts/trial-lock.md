# Floor experiment and forecasting specification

Recorded after source adjudication began and before computing scores or
running the paired trials. All historical comparisons are retrospective.
Prior exposure includes the 118th results, seven known return examples
and the labels identified by the first census pass. The extra 117th
H.R. 6531 return was discovered during adjudication. It did not inform
the 38-case exercise. Its additional text check is a census extension.

## Paired synthetic floor

The primary endpoint is final passage per submitted proposal. Every
generated proposal gets one opportunity at a fixed initial policy. This
isolates a floor decision from selection and spillovers across proposals.
Run [HouseProcedureTrial.java](code/HouseProcedureTrial.java), SHA-256
`4d24a21315aee66c5241fe2e0ef7ae777971506c41cac03bea23508abba78397`,
with the Java 21 simulator sources at 3ad9f94. The local canonical JAR hashes
to `c27e9827c717bb2e7f0080cfe7b3bd2e34df5360d3a3c5393b82bfefa913704b`.
Use 80 world seeds, all integers from 2026122801 to 2026122880. Each world
has 101 voting members and 60 proposals. All members cast yes or no.
Use the existing House probe's two-party generator settings (0.76, 0.74,
0.48, 0.62, 0.46) and standard status-quo-relative strategy. Repeat with
polarization and loyalty set to 0.94 and 0.90, and separately with each
of the concentrated rights harm and compromise dilution generators.
Reusing seeds across panels makes these sensitivities, not 320 independent
draws of a single design.

Each three-bit code is ordered T, A, R.

* T switches a first vote from strict majority to two thirds.
* A permits one pairwise vote on a halfway move toward the chamber
  median against the unamended proposal. Adoption requires a majority.
  Policy location changes. Support, benefit and measured harm are held
  constant within the pair to avoid assuming a gain from moderation.
* R gives any failed proposal a single new majority vote on the same
  floor text. A success always terminates. A fresh second-vote shock is
  drawn for every proposal in advance. Repeat the comparison with the
  first shock reused. This separates a changed threshold from another
  stochastic opportunity.

A unique block indexed by seed, proposal, stage and member supplies the
Gaussian and uniform draws, reused across rule assignments and potential
texts at that stage. The same ballot inputs generate all eight decisions.
Report all arms, single switches conditional on the other two bits and
all seven factorial contrasts. Main effects average over the other bits.
Interactions are differences of those differences with no extra rescaling.
For reference-panel final passage, use 4,999 paired bootstrap resamples
of the 80 whole seeds (Python Random seed 280117). Use the 95th percentile
of the largest absolute centered deviation across the seven contrasts as
the simultaneous half-width. Report the other panels and shock sensitivity
separately. These intervals describe simulation variation only. Secondary
outputs include changed identities of passed proposals, changed enacted
texts, moves from the initial policy, harm and benefit per submission,
support, and the number of additional ballots. No utility weights or
historical interpretation of the generated magnitudes are assumed.

## Retrospective forecasting

Use the [coding lock](coding-lock.md) denominators. Score 117 from 116 as a
development diagnostic. Score 118 from 117, pooled 116–117, and a sequential
partial-pooling comparator fitted once to 116–117. Preserve the old simulator
only for outcomes it reports on the specified denominator. A grant
frequency or scheduled label cannot predict a first procedural attempt
without a separate mapping. No substitution is made for an unavailable
prediction. Use a first-route cell for other direct procedures including
consent and prior orders. Retain both direct access and a sensitivity to
counting indirect events. A special rule enabling a collective suspension
is not a separate direct special-rule decision.

At introduction the two predictors are the sponsor's party relative to
the House majority (Democratic for 116–117, Republican for 118, other or
missing kept separate) and half-year 1 through 4 of the Congress. Use the
test introduction mix, never a test success rate. For each stage combine
cell counts with the training stage's pooled shares at fixed equivalent
sample sizes of 40 for access, 20 for first route, 10 for first disposition
and later route combinations conditional on first route, and 5 for later
passage and return. For eventual passage, sum the branches for immediate
passage, later recovery following a failed passage vote, and later passage
after a nonfinal first disposition. Use the same stage-specific training
pool for sparse cells, then fall back to the all-route training rate if a
whole conditional stage is empty. Evaluate conditional first and any-use
shares both on observed eligible cases and, as a sensitivity, weighting
all introductions by predicted access. For the conditional return test
the observed risk set and route of the failed attempt are known. Distinct
bills are the unit for passage, including a later successful collective
motion exactly once. Exclude an observed first nonfinal disposition from
the denominator of failed votes. Recompute return with all failed votes.

Score aggregate absolute errors, with total variation for distributions.
Leave errors unrounded until display. Show denominator counts, source
ambiguity bounds, and sensitivity to one reassignment where events are
rare. Historical frequencies cover the defined source population.
No election-to-election confidence interval follows from two training
Congresses and a single exposed comparison. Any future confirmatory
comparison needs a different locked endpoint and prior exposure audit.
