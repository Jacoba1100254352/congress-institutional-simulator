# What happened first on the same day?

The proceedings resolve 28 of 33 ties in the action timestamps.
**The House itself discharged the committees in all 28 cases.** The
chronological link runs from a discharge on the floor to a later action
in that proceeding. It supplies no evidence that the committee made a
prior decision to send the bill to the floor.

The [review design](same-day-design.md) fixed the set and the decision
rule after the historical scores were known. The [audit file](data/coverage/same-day-anchors.csv)
links all 33 bills to their records. The initial [chronology](corrected/chronology-by-bill.csv)
and [date-based bounds](corrected/bounds.csv) remain intact.
The point of comparison is **any later substantive action**, which may
be a decision within the same visit. Requiring a distinct later visit
would define a different outcome.

| Congress | Bills with both events | Ordered by date | Added by text | Order still unknown | No later action |
|---|---:|---:|---:|---:|---:|
| 116th | 614 | 526 | 24 | 5 | 59 |
| 117th | 563 | 531 | 3 | 0 | 29 |
| 118th | 600 | 585 | 1 | 0 | 14 |
| All | 1,777 | 1,642 | 28 | 5 | 102 |

For the two development Congresses, 1,084 to 1,089 bills have an ordered
connection out of 1,177 with both events or 1,912 with advancement.
In the 118th the count is 586 of 600 with both events or 1,202 with
advancement. Across all three the range is 1,670 to 1,675. These are
identification bounds for the specified ties. They cannot account for
actions missing from every source.

## How the texts settle 28 cases

* In 27 cases the request names the bill, asks for the committee or
  committees to be discharged and seeks immediate consideration.
  Agreement precedes a separate third reading and passage. For
  [H.R. 8472](https://www.govinfo.gov/content/pkg/CREC-2020-10-02/pdf/CREC-2020-10-02-house.pdf#page=17)
  the request crosses a page break. For H.R. 7347 and H.R. 7440 the word
  “passed” also appears earlier in the text. Searching for the word
  alone would stop too early.
* For [H.R. 6322](https://www.govinfo.gov/content/pkg/CREC-2020-03-31/pdf/CREC-2020-03-31-house.pdf#page=2)
  the Speaker laid the bill before the House. The [Journal, paragraph
  49.4](https://www.govinfo.gov/content/pkg/GPO-HJOURNAL-2020/pdf/GPO-HJOURNAL-2020-2-1.pdf#page=522)
  records discharge of both committees by unanimous consent, then
  consideration, two readings and an amendment. The sequence follows
  from the Journal even though the status file gives no discharge time.
* The Journal supplies a comparison on 31 of the 33 bills, including 26
  consent cases. For [H.R. 8656](https://www.govinfo.gov/content/pkg/CREC-2022-08-12/pdf/CREC-2022-08-12-house.pdf#page=147)
  and [H.R. 8063](https://www.govinfo.gov/content/pkg/CREC-2024-05-08/pdf/CREC-2024-05-08-house.pdf#page=47)
  the Record supplies the sequence without a Journal comparison.
  The [House practice guide, chapter 19, section 1](https://www.govinfo.gov/content/pkg/GPO-HPRACTICE-115/html/GPO-HPRACTICE-115-20.htm)
  discusses discharge by consent. A request alone is insufficient.

## Why five remain unresolved

[House Resolution 5, section 4](https://www.govinfo.gov/content/pkg/BILLS-116hres5eh/html/BILLS-116hres5eh.htm)
authorized consideration of H.R. 21. The [call-up](https://www.govinfo.gov/content/pkg/CREC-2019-01-03-v165/pdf/CREC-2019-01-03-v165-house.pdf#page=32)
and [Journal paragraph 1.29](https://www.govinfo.gov/content/pkg/GPO-HJOURNAL-2019/pdf/GPO-HJOURNAL-2019-2-1.pdf#page=15)
confirm use of the rule. Neither the operative section nor that paragraph
expressly orders the two discharge entries relative to consideration.
We retain the tie under the explicit-text criterion.

For the four suspension bills, the committee reports document earlier
favorable voice votes. Each vote date differs from the date of the
reported action in the pinned status file. A vote to report and filing
a report are different events.

| 116th bill | Committee vote | Recorded report and floor date | Committee source |
|---|---|---|---|
| H.R. 1988 | May 8, 2019 | July 9, 2019 | [116-138, part 1, p. 3](https://www.govinfo.gov/content/pkg/CRPT-116hrpt138/pdf/CRPT-116hrpt138-pt1.pdf#page=3) |
| H.R. 2480 | May 8, 2019 | May 20, 2019 | [116-74, p. 30](https://www.govinfo.gov/content/pkg/CRPT-116hrpt74/pdf/CRPT-116hrpt74.pdf#page=30) |
| H.R. 2942 | July 11, 2019 | July 23, 2019 | [116-166, part 1, p. 4](https://www.govinfo.gov/content/pkg/CRPT-116hrpt166/pdf/CRPT-116hrpt166-pt1.pdf#page=4) |
| H.R. 3941 | Dec 19, 2019 | Feb 5, 2020 | [116-391, p. 11](https://www.govinfo.gov/content/pkg/CRPT-116hrpt391/pdf/CRPT-116hrpt391.pdf#page=11) |

The evidence establishes an earlier committee decision in each case.
It does not date the filing within the day. The timing of the additional
Armed Services discharge on H.R. 2942 is also unknown. Moving these four
votes into the historical advancement series without the same search
on other bills would privilege the cases selected because they tied.

## Reading and reproducing the audit

Each row counts a bill. `discharged` and `reported` count House
action entries, cross-checked against Library of Congress descriptions.
`first_time` and `end_time` belong to the **floor** proceeding.
`later_action=1` requires affirmative evidence of a discharged
committee and a subsequent action. Zero means unresolved within this
set. `earlier_vote` records a separate documented committee event.
For consent proceedings, `record_offsets` gives zero-based character
positions of the discharge phrase, bill mention, assent and later
third reading in the normalized Record window from `record` to
`decision_source`. A discharge position of −1 points to the Journal.
The [program](code/same_day.py) specifies normalization and checks
for competing subjects and repeated Journal headers.

Run `python3 code/same_day.py` from the study directory to check
the retained joins, order assignments and totals without a network.
To repeat the PDF reading using Poppler and the 31 linked files
(about 235 MiB), run

    python3 code/same_day.py --sources ../../../out/same-day --fetch

The optional retrieval checks the pinned hashes of 22 Record PDFs, five
Journal volumes or parts, and four committee reports. Omit `--fetch` to
reuse those files offline. Keep the original inventory if a publisher
replaces a PDF. A raw check in a fresh directory can then document a
new edition separately. The underlying bill histories and rule are
pinned in the main House study.
