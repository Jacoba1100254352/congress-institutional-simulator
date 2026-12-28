# Prospective first-procedure comparison, version 1

Frozen on December 27, 2026, after the retrospective comparison at
`c2d1de8`. This is a local protocol. It has no external registration,
new outcome, or author attestation.

## Exposure audit

The 116th and 117th informed the measurement rules. The 118th informed
case selection, source checks and interpretation of the errors.
The 119th is already in progress. A filename and code audit of the
repository through `c2d1de8` and its source cache found no targeted
119th House series. The five matching roll-file names end in roll 119
from earlier Congresses. Text references in the district data scripts
and metadata concern boundaries. The absence of a tracked series cannot
exclude knowledge outside this repository, including prior chat or
author exposure. No 119th endpoint was read for this audit. Treat the
119th as potentially exposed and leave it out of this test, including
training and benchmark construction.

Reserve the **120th** conditionally. It has yet to begin on this lock date.
Before opening any endpoint, verify the dated code and data seals, document
any intervening access, and preserve the complete source list. If the
endpoint has been used to change the design, report the exercise as
retrospective. Record amendments as separately dated versions. Retain this
one regardless of outcome.

## Single primary test

* Use all introduced H.R. bills in that Congress. One observation enters
  the primary distribution for each bill with a first direct House passage
  attempt under the [coding rules](coding-lock.md) and the documented
  census adjudications. Group deferrals with the original question.
  Classify the first attempt as special rule, suspension or other. Carrier
  adoption, conference action and concurrence do not establish first
  passage attempts. Grant-only and no-attempt cases remain in the roster.
* Use the first complete BillStatus, Clerk, resolutions and Record snapshot
  acquired on or after April 3, 2029, 90 days after the term boundary of
  January 3, 2029. Use the congressional identifier for boundary-day records.
  Archive retrieval dates, member and archive hashes, coverage and coding
  differences. Later corrections are sensitivities. The
  [Twentieth Amendment, section 1](https://constitution.congress.gov/static/files/Literal_Print_of_Constitution_MCT_1.9.26.pdf#page=18)
  gives the term boundary. The data lag is a design choice.
* Fit the frozen sequence to 116–118. Use sponsor party at introduction
  relative to the opening majority in the House organization record and
  the calendar half-year, assigning the final January days to the fourth
  half. Keep other parties and missing parties separate. Freeze the
  organization source before reading outcomes. Average predictions
  over the observed eligible mix. This is conditional on reaching the
  floor. No substantive bill features or later political variables enter.
* Compare total variation with the **118th empirical first-route shares**,
  the latest admissible reference at freeze. The test succeeds if TV is
  at most 0.05 and improves on the reference by at least 0.01. These
  are design margins chosen after exposure to 118. They require at most
  five percentage points of redistributed mass and a one-point gain.
  They have no connection to the old four-category gate. Publish the
  score, cell counts, one-case sensitivity and missing-case bounds
  regardless of the sign. If any first-route or access cases are unresolved,
  report bounds and an inconclusive test. A partial score cannot pass.

## Reproduction boundary

The training units are `results/bill-outcomes.jsonl.gz`, SHA-256
`01dd4cdeeb3fe676d45648d14872411efa12d602f3041645efdf2613fe15a664`.
The sequence lives in `code/forecast.py` at `6249c44`, SHA-256
`98436dd500d3fdd420a7de62828bb9988c985640035d5e94c1be54adf298e663`.
The scorer `code/prospective.py`, SHA-256
`7470c8eeb0b3ffbd43f0cb7cc59cfe498afda98cbf808fc468f83190b64bbcf2`,
accepts a complete introduction file with `bill_id,introduced_date,sponsor_party`
and a separate complete adjudication file with `bill_id,first`. Values
are `special`, `suspension`, `other` or `no_direct`. It requires the
opening majority and snapshot date and refuses pre-closure input. The
current tests use invented identifiers and supply no future evidence.
The historical extractor uses period-specific pins and exceptions. It
cannot supply 120th labels automatically. Independent source reconciliation
of the new release is a prerequisite to using the scorer.
