# Reading a House history

Start with [the reading file](corrected/reading.csv). It joins documentary
evidence to [the corrected ledger](corrected/ledger.csv) on `key`. For
rates over introduced bills use [one row per bill](corrected/bill-outcomes.jsonl.gz),
including the bills with no observed visit. JSONL files contain one UTF-8
JSON object per line, gzip compressed. CSV files have headers and use
UTF-8. A blank field means unavailable or inapplicable. A zero in a count
field is an observed count within that field's scope.

## Units

* `bill_id` identifies a Congress, form and number. `subject` identifies
  the actual question. Keep `chamber`, the year of the vote and its
  roll together. Resolution votes can affect many bills.
* `key` names a row within this edition. Most keys end in a pair of
  source action indices in reverse-chronological XML. `open` means no
  observed closing question. `record` names an event added from the
  Record. Join on the full key. Parsing the field to infer order will fail.
* `phase` distinguishes passage, concurrence, concurrence with a further
  amendment and conference action. `scope` separates individual questions,
  collective members, divided portions, legal effects from a carrier
  (`deemed`) and summaries of a divided decision (`completion`).
  The last two have no separate bill vote.
* The 2,448 entries represent 2,361 passage rows, 76 direct later rows,
  nine deemed effects and two completion summaries. Eight divided portions
  contribute to the 76. Among the 2,361 are 172 collective members. The
  same 17 collective votes include another two H.R. concurrence questions.
  For all 191 members, including other forms, see the [group roster](data/bundle-members.csv).
* `display` and `next_display_key` support reading. `next_passage_key`
  and `later_passage_basis` identify a documented subsequent passage
  attempt. A return after a failed passage vote requires an actual failure
  and remaining risk time. Withdrawals, vacatur, open proceedings and a
  successful recommittal without a passage vote are distinct.

## Dates, procedures and outcomes

The opening and closing Record dates identify the daily issue associated
with the proceedings. They are not a reconstruction of the House Journal's
session numbering. Action dates and times are preserved as reported,
without UTC conversion. Three closing dates cross midnight relative to
the printed issue (116th H.R. 6160 and 6201, 117th H.R. 1319).
The indices, exact source package, latest evidence, XML member hash and
BillStatus URL are in the ledger. The [issue inventory](data/coverage/issue-inventory.csv)
also retains dates with suffixes and volumes with more than one section.

`start_basis` indicates whether an opening action, a printed motion or
renewal, or only the disposition supplies the date. `second` means a
time field was supplied. It carries no guarantee about order within
a second. `day` leaves time unknown. `effect_only` carries the date of
a legal effect or question into the start field for retrieval. No
separate motion time is imputed. `notes` records ties and exceptions.

`motion`, `path` and `threshold` describe the question as posed.
For an ordinary majority use yeas greater than nays. For suspension require
yeas at least twice nays, with a quorum present. A consent proceeding
turns on objection. `outcome` reports the disposition of that row.
`mode` describes how it was obtained. The three `direct_` counts are
published on a bill roll only. The [roll crosswalk](results/roll-crosswalk.csv)
has 953 direct, 17 shared, 189 authority and 208 recommitment rolls.
Its `success` refers to the question voted upon. A vote returning a bill
to committee cannot be coded as passage. See also the
[unrecorded question checks](data/unrecorded-checks.csv).

## Authority and text evidence

`rule_ids` and `rule_clauses` identify the order or orders and clauses.
A vertical bar can separate multiple values. A plus sign within a clause
combines operative sections. `authority_votes` belongs to the order.
`further_provisions` points to [additional orders](corrected/additional-orders.csv)
by resolution and section. § 6 of H. Res. 476 (116th) supplies permission
to suspend, leaving the passage procedure as suspension. `reports_on_orders`
lists distinct House committee-report citations on the resolutions.
See [the HTML texts](data/adopted-orders.jsonl.gz), [file hashes](data/resolution-files.csv),
[linked provisions](data/verified-authorities.csv) and [consent orders](data/consent-orders.csv).
The two `rds` texts are versions received in the Senate. The `rh`
exception for H. Res. 524 is checked against the [Record readback](data/rule-readback.csv).

Amendment opportunities come from the applicable procedure and order.
`amendment_entries` counts attached H.Amdt. identifiers.
[Mechanisms](corrected/amendment-roles.csv) and [vote stages](corrected/amendment-rolls.csv)
separate automatic text, offered amendments, instructions, titles and
other channels. The ledger's older `hamdt_latest_in_window` instead
uses the time window. A difference between the counts is informative.
See [the amendment audit](amendment-findings.md).

For passage, `listed_` fields retain the last introduction, report or
referral version listed by the start day. Of 2,361 rows, 2,135 have
an earlier listing, 205 a same-day tie and 21 no such listing.
Ten of the 2,340 listings lack a machine-readable package.
Neither the listing nor the eventual `published_output` proves which
draft was considered. The text of the motion may depend on committee
prints, reports or changes specified in an order.

| Passage text evidence | Rows | Interpretation |
|---|---:|---|
| `individual_print` | 1,801 | Individual suspension motion in the Record |
| `group_print` | 172 | Printing for the grouped decision |
| `return_print` | 8 | Closed-rule return after a failed suspension |
| `output_package_only` | 366 | Publication after action, without a verified motion body |
| `carrier_output` | 4 | Component of 118th H.R. 815 under H. Res. 1160 § 6 |
| `motion_body_unverified` | 10 | Four failed, five open and one recommitted, each with a listing and rule report |

A printed body has a page, URL and normalized hash. The [printing index](corrected/printing-locators.csv)
identifies extraction boundaries and source hashes. `compared_with` and
`comparison_results` follow the order in the [text pairs](corrected/text-comparisons.csv).
A primary match is a match of normalized strings only. Later proceedings
can also use `senate_input` and conference reports. The [text review](text-findings.md)
explains the residuals and version conflicts.

## Which comparison to use

The first adjudication and scores remain in `results/`. The [later
Record audit](record-extension.md) produced `corrected/`. Within **both**
bill-level panels, `old` retains the historical labels and `corrected`
changes only the Senate attribution on 118th H.R. 4366. `first`,
`any_direct` and `any_passage` use the event coding in that edition.
The return fields apply only at risk. The original 20 and development
expansion are selected cases. Use `sample` in the ledger and
[the review keys](data/review-keys.csv) to identify them and the fixtures.

The [bounds](corrected/bounds.csv) vary stated assumptions one at a time.
They cannot bound every event missed by all sources. To reproduce
the results and see which steps require the original files, see
[the reproducibility instructions](README.md).
