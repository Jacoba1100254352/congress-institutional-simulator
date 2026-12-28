# House attempts, coding lock 1

Recorded December 27, 2026 (US Eastern time) after the registered pilot
and the expansion to all 38 development bills originally coded mixed,
before running the new classifier on the remaining population. The commit
containing this file pins the executable definitions in
[attempts.py](code/attempts.py), the [tests](code/test_attempts.py) and the
[review keys](data/review-keys.csv). The
[original protocol](../house-floor-attempt-study-protocol.md) and old
comparison stay fixed. Any census exception must have an evidence locator,
a recorded reason and a comparison to this initial pass. Keep an unaltered
first pass and report unresolved records. The review is a second read of
different sources by the same workflow. It cannot estimate human agreement.

## Sources and prior exposure

Use the 29,335 introductions in the 116th through 118th Congresses. The
SHA-256 of the original panel is
`d801a86290d2eb7127736ef259a44847fe5d19acff2c4dd738d2f00ba0556f7b`.
Use the six pinned H.R. and H.Res. BillStatus archives, three activity surveys,
all available Clerk House XML rolls in calendar years 2019–24, and rule
texts and daily Records for reviewed decisions. Check archive, member and
action hashes separately. A recorded vote has a chamber, year and roll,
plus its own subject. A bill number and a shared date are insufficient.
Use direct evidence for any text substitution. In particular, the seven
reviewed pairs have two printed bodies and an engrossment apiece. Compare
the sequence of ASCII letters and digits after Unicode NFKC normalization
and lowercasing. This check omits punctuation, case and spacing.

The old aggregate results, the two fixtures, and existing retrospective
work on the 118th were known. The pilot consists of 20 bills, with 12
originally mixed. The other 26 bring reviewed development coverage to 46.
Rank two and three in each original no-floor stratum (eight additional
cases) are reserved for a negative check after this lock. They do not
supply a false-negative rate for all bills.

## Observation rules

1. A direct attempt begins at a substantive House consideration or motion
   for passage. Separate a later motion to concur, adoption of a conference
   report, and a new passage motion. Merge postponement, resumption, debate
   and disposition of the same question. An explicit decision without its
   opening signal is flagged. A pending motion at closure remains open.
2. Code a direct suspension only from the actual motion or consideration,
   a special rule from the operative authority for that question, and all
   remaining known routes in the third first-route cell. A report or grant
   alone does not establish use. Record ordinary consent, prior orders,
   eligible but unused grants, and rule-borne changes separately. Deemed
   effects need both the operative provision and adoption. A carrier vote
   is never a second direct bill roll. A consent request that meets an
   objection does not itself decide a passage question.
3. For House suspension require twice as many yes as no votes. Ordinary
   passage requires more yes than no. Present votes contribute to neither.
   Do not impute counts to voice, consent, bundled, deemed or unknown
   dispositions. Keep floor rights, self-executing text and recorded
   amendment actions in separate fields. Record explicitly when text is
   described but unavailable.
4. Keep original calendar dates, times and source positions. Use precise
   order only across days or distinct times, except where an operative
   clause explicitly sequences actions. A document position orders the
   display of ties. It is insufficient for an inference about temporal
   order. Look for any later substantive floor event after advancement,
   including a return. Keep same-day-only ties without a dependable
   committee time unresolved. Preserve the original co-occurrence count.
5. Independently reconcile clerk subjects and vote questions, including
   apparent omissions, the activity-survey grant by measure and adopted
   resolution, and candidate indirect effects in both directions. Use
   the original BillStatus member, zero-based action index, printed page
   or vote identifier as locator. Record discrepancies before resolution.

## Outcomes fixed before census scoring

Use the 116th and 117th for development. Compare the 118th retrospectively
to the 117th, the pooled two Congresses (ratios of summed units), and the
original simulator for commensurable endpoints. Report the old four-way
comparison on the original frame, then the H.R. 4366 Senate-only correction.
Keep the original tolerance of 0.100 attached only to the original score.

* Primary measurement outcome is the partition of the 38 original mixed
  development labels into failed passage with return, subsequent direct
  concurrence, other direct combinations and unconfirmed overlap. A
  source description mentioning suspension without a focal suspension
  motion cannot establish a direct combination.
* Primary predictive outcome is first-route total variation, half the
  sum of absolute share differences, among bills with an identifiable first
  direct House passage attempt. Use suspension, special rule and other.
  The two any-use indicators combine direct passage and subsequent
  concurrence or conference motions on these same eligible bills. Their
  joint four cells have a separate TV. Also report a passage-only
  sensitivity and the effect of counting carrier procedures separately.
* Use absolute error for direct access and for eventual House passage per
  introduction. Report deemed-only dispositions separately and show their
  inclusion as a sensitivity. A failure at risk is a resolved failed
  direct passage attempt with a later House passage opportunity in the same
  Congress (a later observed House passage business day). The numerator
  counts a later direct passage attempt on that bill, not concurrence.
  Show same-day-only and terminal cases and the all-failures sensitivity.
  Undefined ratios are missing.
* Show counts for introductions, eligible bills, attempts, decisions and
  failed attempts. For unresolved linkage report the minimum and maximum
  shares after assigning uncertain observations to neither or either
  category. Distinguish these bounds from uncertainty in future Congresses.
  Check the union of the source streams for uncovered candidates. Bounds
  conditional on this union cannot exclude omissions common to every source.
* For a transparent sequential comparison, learn pooled probabilities
  of access, procedure, first success and return with partial pooling by
  whether the sponsor belongs to the House majority and introduction
  half-year within the Congress. Retain a separate unknown-party stratum.
  Back off sparse cells to the stage-specific pooled distribution.
  Record the executable specification, pooling strength and uncertainty
  method before scoring. Use no post-introduction predictors for access.
  A retrospective improvement can motivate another test. With one
  exposed temporal comparison it cannot establish predictive validity.

Close events at the end of each Congress in its pinned histories. No reading
of new Congress endpoints is authorized by this design. Precommit the separate
synthetic seeds and switches before a paired run. Report the pairing and
the unit of uncertainty. No result in the paired study is an estimate of a
causal effect in Congress.
