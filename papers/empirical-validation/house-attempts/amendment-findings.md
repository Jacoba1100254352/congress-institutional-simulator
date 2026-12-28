# When an amendment number fails to identify a question

This is a descriptive extension after scoring. See [the recorded design](amendment-review.md).
It leaves the score, amendment-window flags, prospective procedure and frozen
model untouched. The earlier flags measure last actions within an interval.
The additional links measure the act described, including changes ordered
by a resolution and votes that precede the last action.

## Count entries, questions and motions separately

The pinned bill records list 2,433 distinct H.Amdt. entries on 290 H.R.
measures. The following partition is by entry. An en bloc entry can contain
many proposals. One proposal can have more than one vote. None of these
counts measures how many opportunities members had to offer amendments.

| Mechanism | Entries | Evidence on disposition |
|---|---:|---|
| Individual floor entry | 2,067 | 1,442 agreed, 594 failed, 24 withdrawn, 7 points of order sustained |
| En bloc | 176 | 154 agreed, 22 failed |
| Change given effect by a rule | 168 | 167 by the passage order, one by a further order |
| Consent | 12 | 12 without objection |
| Return with instructions | 7 | 7 agreed |
| Amendment to title | 3 | 1 agreed, 2 failed |

The fields in [amendment roles](corrected/amendment-roles.csv) preserve
the original action result and time alongside the assignment.
[Descriptions](data/amendment-descriptions.jsonl.gz) supply the XML
position within the bill, sponsor type, purpose and description, where
available. The classification uses printed signals, status descriptions
and recorded authority. The residual individual category can include
packages that the description does not identify as such. Two consent
entries lack descriptive text. For a check on grouping see
[September 15, 2022, H7858](https://www.govinfo.gov/content/pkg/CREC-2022-09-15/pdf/CREC-2022-09-15-house.pdf#page=14).

Of 103 entries on closed considerations, 98 concern rule effects, two
concern instructions and three concern titles. An entry does not by
itself show that the rule allowed a floor amendment to the bill.
For example, [roll 206](https://clerk.house.gov/evs/2023/roll206.xml)
concerned an amendment to H. Res. 383. The House then
[adopted the rule](https://clerk.house.gov/evs/2023/roll207.xml).
[Sections 1 and 3](https://www.govinfo.gov/content/pkg/BILLS-118hres383eh/html/BILLS-118hres383eh.htm)
and [the offered amendment](https://www.govinfo.gov/content/pkg/CREC-2023-05-10/pdf/CREC-2023-05-10-house.pdf#page=16)
explain the corresponding entry on H.R. 2.

The extra [resolution review](corrected/additional-orders.csv) classifies
40 previously unassigned literal references in 618 adopted texts. Six
rows attach to five existing passage attempts. For instance,
[H. Res. 803](https://www.govinfo.gov/content/pkg/BILLS-117hres803eh/html/BILLS-117hres803eh.htm)
supplements H. Res. 774 during consideration of H.R. 5376. The change is
H.Amdt. 142. The additional references yield no new passage attempt.
This screen depends on literal references and identified orders. It
cannot exclude every indirect effect from another resolution.

### Five clock exceptions and eight successful recommittals

[Page locators and file hashes](data/amendment-locators.csv) cover the
exception checks. Under the 116th Congress, H.Amdt. 858 and 859 have
missing action dates. The proceedings show the corresponding substitutes
on H.R. 7027 (H3897) and H.R. 7617 (H3994). H.Amdt. 605 and 814 in the
116th and 1225 in the 118th are title amendments after passage (H7440,
H1637, H5806). All five can be associated with a consideration while
retaining two missing and three out-of-window clocks. A further example,
117th H.Amdt. 317 (H7848), has a non-dispositive last-action label.
The order and proceedings give effect to the substitute.

The [crosswalk](results/roll-crosswalk.csv) contains 208 recorded
recommitment questions. Seven successful motions in the 116th involved
an immediate report with an amendment under the same order. The eighth,
[H.R. 2925 on May 1, 2024](https://clerk.house.gov/evs/2024/roll175.xml),
ended the initial consideration before a passage decision. It returned
under H. Res. 1194 and [passed May 8](https://clerk.house.gov/evs/2024/roll191.xml).
None enters the denominator of returns after a failed passage vote.

## Final votes miss earlier decisions

Match on session year and roll and verify the date, actual subject, totals
and result. The 1,082 final recorded amendment questions link to 1,082
entries. The reverse screen finds 1,086 relevant Clerk questions. Four
additional votes precede a fresh House vote under
[Rule XVIII, clause 6(h)](https://rules.house.gov/sites/evo-subsites/republicans-rules.house.gov/files/documents/118/Additional%20Items/118-House-Rules-Clerk-v2.pdf#page=37).
In each the votes of Delegates or the Resident Commissioner were decisive
in the Committee of the Whole. All four initial rejections became adoptions.

| H.R. in 118th | Year and rolls | Committee yea to nay | House yea to nay | Record |
|---|---|---|---|---|
| 2670 | 2023, 311 and 312 | 216 to 216 | 214 to 213 | H3563 |
| 4394 | 2023, 549 and 550 | 208 to 209 | 207 to 204 | H5146 |
| 8070 | 2024, 266 and 267 | 212 to 212 | 211 to 208 | H4041 |
| 8752 | 2024, 290 and 291 | 206 to 208 | 204 to 203 | H4212 |

[Both decisions](corrected/amendment-rolls.csv) have direct Clerk links.
[The Record check](data/de-novo.csv) also separates changes in participation.
Other members ceased casting yea or nay votes in two pairs. The second
tally is an observed vote, not an estimate obtained by subtracting six
people from the first roll.

## What if the join used the printed number?

This deliberately weak [diagnostic](corrected/local-number-test.csv)
tests the interchangeability of two fields. It does not attribute the
method to any prior study. Where both numbers exist on the final roll,
the integer in the bill action and the Clerk amendment number agree
830 times in 1,072 pairs. For 241 the values differ by one and for one
they differ by three. Even a matching number can be ambiguous. For
H.R. 21 the Clerk labels both [roll 74](https://clerk.house.gov/evs/2023/roll074.xml)
and [roll 75](https://clerk.house.gov/evs/2023/roll075.xml) as number 48.

| Keys with integer number | Right roll | Wrong roll | Of wrong, opposite outcome | Ambiguous | No match | Missing input |
|---|---:|---:|---:|---:|---:|---:|
| Congress and bill | 825 | 156 | 79 | 5 | 88 | 8 |
| Congress, bill and date | 825 | 147 | 74 | 5 | 97 | 8 |

Each row uses all 1,082 final questions. The opposite-outcome column is
a subset of wrong links. On H.R. 2740 the 116th H.Amdt. 340 has index
075. Its [roll 324](https://clerk.house.gov/evs/2019/roll324.xml) labels
it 74 and records defeat 188 to 225. Selecting 75 on that date yields
[roll 325](https://clerk.house.gov/evs/2019/roll325.xml), adopted 414 to
6. Date restrictions alone cannot cure this error.

These are counts for a bounded corpus, conditional on the linked
identifiers and the recorded questions. They do not estimate a
population error rate outside the frame. Source rechecks are programmatic
and documentary. An independent human coding agreement rate remains
unknown.
