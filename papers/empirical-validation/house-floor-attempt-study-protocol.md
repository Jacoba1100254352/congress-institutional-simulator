# House Floor Attempt Study

Protocol recorded December 3, 2026. The sequential model and its evaluation
are a new study. The published agenda-control study remains the fixed
reference for its original four-route comparison.

## Study questions

1. Can primary records distinguish a bill reaching the floor, its first
   procedure, a defeat, a later attempt, and eventual House passage?
2. Does modeling those steps improve retrospective agreement with House
   records over the original simulator and historical-rate baselines?
3. In paired synthetic worlds, how do the suspension threshold, amendment
   opportunities, and a second attempt affect which bills pass?

The first question tests the data. The second evaluates procedure and
outcome prediction. The third estimates the simulator's response to rule
changes with proposals and preferences held fixed.

## Development pilot

Select 20 bills from the committed House agenda-control panel. For each of
the 116th and 117th Congresses select six mixed-route bills, one
special-rule-only bill, one suspension-only bill, and two bills with no
recorded floor consideration (one with and one without recorded committee
advancement). Within each stratum sort ascending by the SHA-256 of the UTF-8
string `house-floor-pilot-v1:<bill_id>`. The route labels are sampling
strata inherited from the original panel. They do not determine the new
coding. Expand the source review to all 38 development bills originally
labeled mixed once the attempt definitions can be applied consistently.

Use H.R. 9495 (118th) to check a failed suspension followed by passage under
a special rule. Use H.R. 4366 and H. Res. 1061 (118th) to check indirect
resolution linkage and Senate-action exclusion. These are already known
examples and are outside sample summaries.

## Observation and coding

The population unit is an introduced H.R. measure in a completed Congress.
Record evidence events with the bill identifier, chamber, legislative
date, time and time precision when available, action subject, procedure,
and stable source reference. Record the actual or described text version
when the source supports it. A bill number alone does not identify a text
version. Record any carrier resolution and operative clause separately
from a recorded vote, with the subject of that vote.

An attempt begins with substantive consideration of the measure or a
passage motion. Continued debate and postponement of the question belong
to the same attempt absent a new motion. Distinguish ordinary passage,
passage under suspension, and concurrence in a Senate amendment or a
conference report. Record further consideration of a new text or new
question explicitly. A consent request, rule adoption, and amendment vote
are distinct events. Attribute deemed dispositions only when operative
language establishes them. For formal passage decisions record yes/no
counts only when published, and distinguish voice vote and unanimous
consent from a recorded roll call. The suspension threshold is two-thirds
of members voting, with a quorum present. Record actual opportunities to
offer amendments separately from adopted amendments and the authority for
each. Leave missing or conflicting evidence visible.

Use the pinned GovInfo H.R. and H.Res. histories, official House Clerk XML,
and the adopted rule or Congressional Record to resolve disputed
attribution or amendment rights. Preserve source versions and provide
enough evidence to reconstruct the coding. Review disputed cases in a
second pass against the underlying records before using them as model
targets.

For the committee-to-floor diagnostic, retain published co-occurrence and
report ordered events separately. A subsequent substantive floor event
can establish a chronological connection after an earlier floor visit.
Same-date events without reliable order belong in an unresolved category.
Chronological order alone does not establish that committee advancement
caused floor access.

## Evaluation boundaries

Use the 116th and 117th Congresses for development. The 118th has been
inspected in prior studies and is a retrospective comparison. Its
original route composition tolerance and result stay attached to the
original study. For comparable historical outcomes use the previous
Congress and pooled development shares as fixed benchmarks, alongside
the frozen simulator for outcomes it actually reports. Report absolute
rate error for floor access and passage, total variation for first-route
shares conditional on floor access, and absolute error for return after
a failed passage attempt. Use introduced bills for access and unconditional
passage, and resolved failed attempts at risk of return for the retry
metric. Report counts and unresolved cases with each denominator. Use
the old bill-level four-route categories only for equivalent comparisons.
The pilot is stratified and supplies no census rate.

Report paired differences by world seed for the synthetic comparisons.
Before scoring, record the model revision, seed list, exact variants and
data versions. Compare to the specified baselines and report uncertainty
and differences by Congress; a retrospective improvement is a development
finding. A prospective validation requires a separate versioned protocol
with a fixed endpoint, closure rule, comparator and acceptance tolerances
before that endpoint is inspected. Audit prior exposure before any claim
about the 119th. If exposure cannot be ruled out, reserve a later cohort
and report the current comparisons as retrospective.
