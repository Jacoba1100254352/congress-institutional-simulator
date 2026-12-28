# Which text went to the floor?

A recorded roll identifies the decision. The version that the Clerk
publishes afterward can differ from the one printed with the motion. A
second printing can also conflict with the first. Our [post-score
readback](text-extension.md) identifies these differences without treating
them as new motions, as proof that members saw a particular draft, or as
evidence that a word change caused a vote.

## Count the questions first

The [locator index](corrected/printing-locators.csv) contains 1,801
individual suspension motions on passage and 172 additional printed
bodies on 17 collective motions. Each member of a collective question has a
bill identifier. It shares the vote with the other members. The 1,801
motions divide into 1,606 individual passes, 172 vacated for collective
passage, 19 failed votes and four withdrawals. There are 1,798 distinct
bills. Three appeared twice individually. Senate amendments, conference
reports, special-rule first attempts and the two additional cases of
collective concurrence are outside this exercise.

| Ordered comparison | Bills | Primary matches | Additional matches under the looser rule | Other differences |
|---|---:|---:|---:|---:|
| Individual passage to engrossment | 1,606 | 1,332 | 173 | 101 |
| Individual motion later vacated to engrossment | 172 | 144 | 18 | 10 |
| Individual motion to collective printing | 172 | 170 | 0 | 2 |
| Collective printing to engrossment | 172 | 144 | 17 | 11 |
| Withdrawal to renewal | 3 | 0 | 0 | 3 |
| Failed vote to special-rule return | 8 | 6 | Not applied | 2 |

The first two rows exhaust the 1,778 successful suspension paths. Other
rows revisit some of the same bills. The [denominators by Congress](corrected/text-counts.csv)
and [pairwise hashes](corrected/text-comparisons.csv) are separate from
the population scores. We found the expected House engrossment for all ten
of the successful motions without a machine-readable publication link in
BillStatus. In the 117th Congress H.R. 5961 and H.R. 5982 and in the
118th H.R. 7339 have incomplete GovInfo HTML. The corresponding PDFs
supply the ending and attestation. Both sets of hashes remain in the
index. Table breaks matter in all three.

The primary comparison retains ASCII letters and digits after Unicode
NFKC normalization and lowercasing. Punctuation, decimal points and some
non-ASCII characters disappear. Even a primary match cannot establish
legal identity. The exploratory secondary comparison additionally folds
accent marks, small number words, some section labels, broken lines and
subscript or superscript tags. A difference can reflect typography,
extraction, a different text, or a combination. We never sum the two
match types as verified equivalences. The [diagnostic spans](corrected/text-spans.jsonl.gz)
show the changes between normalized strings. Short local matches anchor
each span. The spans describe the strings without assuming a unique
alignment. The independent [retry comparison](data/retry-text.csv) and
[additional return](data/additional-retry.csv) retain separate bodies.

## Two versions on one motion

**H.R. 4764 (116th).** The [weekly schedule](https://docs.house.gov/floor/Default.aspx?date=2020-09-28)
shows a technical correction on September 29. Its [version 2](https://docs.house.gov/billsthisweek/20200928/BILLS-116hr4764-SUSv2.pdf#page=6)
matches the [motion printing on H4996](https://www.govinfo.gov/content/pkg/CREC-2020-09-29/pdf/CREC-2020-09-29-house.pdf#page=32).
The [engrossed bill](https://www.govinfo.gov/content/pkg/BILLS-116hr4764eh/pdf/BILLS-116hr4764eh.pdf)
matches [version 1](https://docs.house.gov/billsthisweek/20200928/BILLS-116hr4764-SUSv1.pdf#page=6).
Section 5 in the earlier copy includes material on extramural funding
and current federal employment. The later copy omits these report items.
The single [deferred vote](https://clerk.house.gov/evs/2020/roll211.xml)
does not answer which copy each member relied on.

**H.R. 935 (117th).** The [weekly item](https://docs.house.gov/floor/Default.aspx?date=2022-05-09)
was updated at 3:52 p.m. on May 10. BillStatus records the motion just
before 3:59 p.m. The [revised file](https://docs.house.gov/billsthisweek/20220509/BILLS-117hr935-SUSv1.pdf#page=11)
matches [H4747](https://www.govinfo.gov/content/pkg/CREC-2022-05-10/pdf/CREC-2022-05-10-house.pdf#page=23)
and uses the year ending December 31, 2021. The [earlier copy](https://docs.house.gov/billsthisweek/20220509/BILLS-117hr935-SUS.pdf#page=11)
and [engrossment](https://www.govinfo.gov/content/pkg/BILLS-117hr935eh/pdf/BILLS-117hr935eh.pdf#page=12)
use 2020. A subsection reference also differs. In both examples the
engrossed PDF and HTML agree under the primary rule. The available
records leave the cause of both discrepancies unresolved.

These two cases motivated a search for [earlier public editions](corrected/earlier-editions.csv)
among 39 selected bills with versioned links. Of 49 candidate paths, 42
returned PDFs covering 35 bills. One was also on the schedule. There
were 38 numbered full files, two unnumbered drafts and two substitutes
comparable only after the enacting clause. In 34 cases the printed
timestamp preceded that of the scheduled copy. The other eight lacked
a comparable pair of timestamps. Seven paths lacked a usable document.
Only the two motivating bills showed all three features together, an
earlier timestamp, the listed copy matching the motion, and a different
earlier copy matching the engrossment. This is an exposed diagnostic
on a targeted set. A production timestamp does not establish a posting
time or distribution to the House.

## Reprinting and correction

* **H.R. 1877 (117th).** [H3686](https://www.govinfo.gov/content/pkg/CREC-2021-07-20/pdf/CREC-2021-07-20-house.pdf#page=14)
  prints consultation as discretionary and matches the [posted text](https://docs.house.gov/billsthisweek/20210719/BILLS-117hr1877-SUS.pdf#page=5).
  The collective printing on [H3719](https://www.govinfo.gov/content/pkg/CREC-2021-07-20/pdf/CREC-2021-07-20-house.pdf#page=47)
  makes consultation mandatory and matches the [introduced text](https://www.govinfo.gov/content/pkg/BILLS-117hr1877ih/html/BILLS-117hr1877ih.htm).
  [H. Res. 535 §7(b)](https://www.govinfo.gov/content/pkg/BILLS-117hres535eh/html/BILLS-117hres535eh.htm)
  refers to the form originally offered. The [engrossment](https://www.govinfo.gov/content/pkg/BILLS-117hr1877eh/html/BILLS-117hr1877eh.htm)
  also uses discretionary wording. We retain the conflicting printing.
  There is no separate amendment vote here.
* **H.R. 2471 (117th).** Compare [H3180 onward](https://www.govinfo.gov/content/pkg/CREC-2021-06-28/pdf/CREC-2021-06-28-house.pdf#page=22)
  with [H3258 onward](https://www.govinfo.gov/content/pkg/CREC-2021-06-29/pdf/CREC-2021-06-29-house.pdf#page=16).
  The differences involve spelling and accents. The scheduled text matches
  the [engrossed PDF](https://www.govinfo.gov/content/pkg/BILLS-117hr2471eh/pdf/BILLS-117hr2471eh.pdf).
  The HTML's rendering of a name changes the primary hash.
* **H.R. 6201 (116th).** After the vote the House gave general
  [technical authority](https://www.govinfo.gov/content/pkg/CREC-2020-03-13/pdf/CREC-2020-03-13-house.pdf#page=20).
  [H. Res. 904](https://www.govinfo.gov/content/pkg/BILLS-116hres904eh/html/BILLS-116hres904eh.htm)
  subsequently directed five specific replacements. Divisions A, C, E and
  G match the [House engrossment](https://www.govinfo.gov/content/pkg/BILLS-116hr6201eh/html/BILLS-116hr6201eh.htm)
  under the primary rule. In F two section labels and a conjunction differ.
* **H.R. 5763 (117th).** A later [order by unanimous consent](https://www.govinfo.gov/content/pkg/CREC-2021-10-28/pdf/CREC-2021-10-28-house.pdf#page=71)
  specified an insertion. Applying just that insertion reproduces the
  [engrossed body](https://www.govinfo.gov/content/pkg/BILLS-117hr5763eh/html/BILLS-117hr5763eh.htm)
  under the primary rule. The [order locators](corrected/correction-locators.csv)
  and [division checks](corrected/correction-comparisons.csv) isolate
  these corrections from additional votes.

## What the floor postings leave unresolved

The [selection](corrected/text-flags.csv) identifies 139 motions in 77
weeks. We froze [145 scheduled links](data/printing/postings.csv), retaining
both files for six motions. Of these files 143 appear under suspension
and two under a general heading. Two titles identify schedule entries
with blank numbers. Fifteen files have draft placeholders. The weekly
section alone never assigns a procedure. See the [comparison by source](corrected/posted-comparisons.csv),
including eight additional checks.

At least one full posting matches the motion for 116 of the 139 keys.
For H.R. 7024 (118th) the substitute matches after the enacting clause.
The FedRAMP file for H.R. 8956 (117th) is a scan. [PDF page 2, line 24](https://docs.house.gov/billsthisweek/20220926/BILLS-117-hrFedRAMP-SUS.pdf#page=2)
prints the executive order number without the abbreviation in the
engrossment. This is a local check only. Among the remaining 21 keys
we identified the following visible differences. A classification names
a feature to check and makes no claim about the full legal effect.

| Feature | 116th | 117th | 118th |
|---|---|---|---|
| Table headings, order or pagination | 299, 3504, 7575 | 5961, 5982, 7776 | 7316, 7339, 8812 |
| Posting matches the renewal | 6589 |  | 4259 |
| Incomplete printed start | 3349 | 1281 |  |
| Internal references, line digits, spelling or labels | 317, 6201 | 391, 2471 | 300, 4132 |
| Other wording differences | 3151, 4713 |  |  |

For H.R. 8812 the later scheduled version differs at a table. The other
file has additional differences. For H.R. 6092 the weekly files include
both withdrawn and renewed versions. The independent comparison of the
two printings remains the evidence for a change. A particularly useful
check on linkage is [H9083](https://www.govinfo.gov/content/pkg/CREC-2019-11-20/pdf/CREC-2019-11-20-house.pdf#page=23).
The heading identifies H.R. 295, but the motion, disposition and wetlands
language identify H.R. 925. The heading is preserved literally.

These are counts of comparisons. No disagreement was coded as an extra
vote, and no disagreement by itself establishes which policy was adopted.
