# Suspension text readback

Recorded December 27, 2026 (Eastern) after the initial retrospective scores.
The eight pairs with negative votes and the three newly located same-day
withdrawals already have body comparisons. Each of the latter changed
text. This observation motivates a broader descriptive check. The comparison
can test the measurement procedure. It cannot estimate the effect of
switching routes on passage.

## Scope and rule

* Enumerate individual House suspension **passage** motions from
  [the first ledger](results/ledger.csv) and add the four independently
  located [withdrawals](data/coverage/withdrawals.csv). Include initial
  suspensions vacated for collective consideration. Keep Senate-amendment
  and conference questions outside this body comparison.
* Locate the printed bill between its numbered heading and the return to
  proceedings. Retain date, page, order of occurrence, text hash and any
  ambiguity. Use the existing normalization for comparisons, Unicode NFKC,
  lower case, then only ASCII letters and digits. This ignores punctuation
  and some symbols. It cannot establish legal identity. Record line-break,
  page furniture or character corrections separately from literal matches.
* Retrieve the House engrossment for a successful suspension, including
  passage on a collective motion. Keep any later printing separate. For
  a motion that did not pass, report the available body or absence. Compare
  it to a later body only where a distinct motion occurred. Keep the
  previously coded failed-and-returned pairs and same-day renewals separate.
* Report coverage for all individual motions, individual successes, the
  collective path and unverified cases. Investigate mismatches. Preserve
  unresolved documents, aliases, and the fact that a matching engrossment
  alone cannot prove a vote on a particular version. Separate outcomes and
  phase definitions are unchanged. Use only the exposed 116th through 118th
  Congresses.
