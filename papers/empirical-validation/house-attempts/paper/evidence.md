# Evidence and replication

::: subtitle
When House bills return to the floor
:::

## Which observations were known?

The December 3, 2026 protocol asks about measurement, prediction and
a controlled floor experiment. The original House agenda-control panel
and its failed procedure test were already visible. In particular,
H.R. 9495 and H.R. 4366 in the 118th served as known examples.
They enter the full population but neither development sample.

### Sampling and sequence

1. **Original pilot.** Within each of the 116th and 117th Congresses,
   sort each stratum by SHA-256 of the UTF-8 string
   `house-floor-pilot-v1:<bill_id>`. Select six mixed, one special only,
   one suspension only and one no-floor bill from each committee-advancement
   stratum. An independent implementation recovered all 20 identifiers,
   ranks, source hashes and stratum sizes. Sixteen bills supplied 17
   passage questions plus four on Senate changes.
2. **Expansion.** Add the remaining 26 bills originally marked mixed.
   Among all 38 development cases, 27 lacked direct overlap, five had
   subsequent concurrence and six returned after defeat. The sample
   identifies coding problems. Its selection precludes estimating
   population shares.
3. **Lock and census.** Fix the attempt definitions and review keys.
   The census identified another return on H.R. 6531. Fix the stage model,
   scoring and paired design before computing the new errors or generating
   the synthetic outcomes. Preserve the earlier calibration in full.
4. **Subsequent work.** Retain the scored census. Add a Record-first
   search after discovering the omitted motion on H.R. 978. Recompute
   the same outcomes on the amended histories. Studies of membership,
   text conflicts, amendment links, CRS agreement and member switches
   are descriptive follow-ups. They did not select the model.

The study directory contains the coding and trial locks, the dated
deviation notes and the initial `results/` beside `corrected/`.
Within both panels, the variable `corrected` changes only the Senate
attribution. The directory name denotes the broader Record review.

::: page
## Searching for missing actions

[GovInfo BillStatus](https://www.govinfo.gov/bulkdata/BILLSTATUS)
provides 29,335 H.R. histories with 166,060 actions. We retained 25,101
candidate actions on 2,250 bills and checked titles, references
and actions in 4,432 H.Res. histories. A separate search went from the
daily Congressional Record back to the measures.

Table S1. Coverage of the daily editions

| Volume | Issues | House sections | Continued | Inserts | Digest only | Distinct H pages |
|:---|---:|---:|---:|---:|---:|---:|
| 165 | 211 | 193 | 3 | 4 | 18 | 11,573 |
| 166 | 225 | 163 | 0 | 4 | 62 | 8,789 |
| 167 | 223 | 167 | 1 | 1 | 56 | 7,773 |
| 168 | 204 | 164 | 1 | 5 | 40 | 9,977 |
| 169 | 215 | 184 | 5 | 1 | 31 | 6,943 |
| 170 | 198 | 167 | 0 | 1 | 31 | 7,351 |
| **All** | **1,276** | **1,038** | **10** | **16** | **238** | **52,406** |

::: note
The 1,302 retrieved sections and digests have source and file hashes.
Issue numbers run from 1 to the final number within each volume.
The page audit accounts for 538 isolated even-number gaps and three
printed ranges covering 1,418 additional numbers.
:::

The [collection inventories](https://www.govinfo.gov/sitemaps)
yielded 1,275 packages in 2019–24. We removed two belonging to the
previous Congress, restored the missing [May 31, 2023 issue 93](https://www.govinfo.gov/content/pkg/CREC-2023-05-31-i93/pdf/CREC-2023-05-31-i93-house.pdf)
and included the last two editions of volume 170 in January 2025.
We kept the volume and book identifiers when dates alone could not
distinguish editions.

The reverse search produced 7,320 signals. Of 576 outside the initial
windows, 315 were requests the chair did not entertain. Other signals
include sponsorship, authority and references to adjacent business.
Six printed identifier conflicts required the actual motion, other
records and the outcome. Searching text can miss an irregular phrase
or a damaged page. Complete issue numbering cannot establish complete
detection.
:::

::: page
## What the House actually decided

Among 685 candidate resolutions we reviewed 618 adopted orders.
The [Rules Committee surveys](https://rules.house.gov/resources/surveys-and-journals-activities)
provided 354 H.R. grant entries. Of those, 327 agree with an operative
link, 18 lack adoption, eight do not establish direct use and one
lists H.R. 3775 where [H. Res. 667](https://www.govinfo.gov/content/pkg/BILLS-117hres667eh/html/BILLS-117hres667eh.htm)
governs H.R. 3755. Six operative links are additional to the table,
including the corrected bill in that pair. The audit has 360 rows.
Other authority links, including those for later stages, are separate.

Table S2. Recorded questions by the subject of the roll

| Congress | Direct | Collective | Authority | Recommit | Mapped rolls |
|:---|---:|---:|---:|---:|---:|
| 116th | 245 | 0 | 65 | 72 | 382 |
| 117th | 399 | 17 | 64 | 58 | 538 |
| 118th | 309 | 0 | 60 | 78 | 447 |
| **All** | **953** | **17** | **189** | **208** | **1,367** |

::: note
Seat-level records from 3,193 Clerk files were recounted. A separate
Voteview index contained 3,183 rows. Both crosswalks agreed on these
1,367 tallies. The smaller total is sufficient for this check alone.
Other recorded questions include the amendment votes in Table S7.
:::

### Evidence without an individual roll

We checked printed subjects and outcomes for 1,126 unrecorded direct
decisions. They include 1,051 suspension decisions, a separate voice
vote with a quorum check and 74 consent dispositions. The suspension
decisions include 30 resumed proceedings and [one fresh decision](https://www.govinfo.gov/content/pkg/CREC-2020-10-01/pdf/CREC-2020-10-01-house.pdf#page=94)
after the House vacated the order for yeas and nays. The checks
assign no member counts.

A second search used the four pilot negatives plus the next two hash ranks
in each negative stratum, eight cases held back from coding development.
We checked raw action wording, rule titles and related bills, surveys,
Clerk and Voteview records. None produced a direct question. Neither the
negative check nor the documentary comparison measures agreement between
independent human coders.
:::

::: page
## Separating attempts and effects

A question can have several procedural steps. For H.R. 6538, debate and
postponement on June 21, 2022 and the adverse vote the next day form
one attempted passage. A new order authorized the July 13 vote. A
reconsideration motion laid on the table does not begin a new attempt.

Table S3. Components of the reading file

| Unit | 116th | 117th | 118th | Total |
|:---|---:|---:|---:|---:|
| Individual passage decision | 779 | 555 | 673 | 2,007 |
| Passage in collective motion | 0 | 172 | 0 | 172 |
| Proceeding vacated | 0 | 172 | 0 | 172 |
| Motion withdrawn | 2 | 1 | 1 | 4 |
| Recommitted before passage | 0 | 0 | 1 | 1 |
| Still open | 0 | 1 | 4 | 5 |
| Direct subsequent question | 36 | 31 | 9 | 76 |
| Completion of divided question | 1 | 1 | 0 | 2 |
| Deemed effect | 1 | 5 | 3 | 9 |
| **Total** | **819** | **938** | **691** | **2,448** |

::: note
The first six rows sum to 2,361 passage entries. Eight divided portions
are among the 76 subsequent rows. The two summaries and nine deemed
effects add no separate direct bill vote.
:::

**Renewals.** Three of the four withdrawals were followed by amended
motions on the same day. The first and second texts differ for H.R. 6092
and 6589 (116th) and H.R. 4259 (118th). The 2020 Journal records only
the amended passages. For H.R. 978 the 2021 Journal, § 96.22 and
124.25, records postponement and withdrawal. No renewed motion follows.
Journal coverage for the later years was unavailable for this check.

**Recommitment.** Seven of eight successful motions to recommit
provided for immediate reporting with instructions in the 116th. The
eighth sent [H.R. 2925](https://clerk.house.gov/evs/2024/roll175.xml)
back on May 1, 2024. A new rule led to [passage on May 8](https://clerk.house.gov/evs/2024/roll191.xml).
The initial question was never a failed passage vote.
:::

::: page
## Chronology and uncertainty

The original committee-to-floor ratio counted bills with both events.
Of the 1,176 development bills it counted, 97 reached the floor first,
36 had both events on the same date and 1,043 had advancement on an
earlier day. We rechecked later direct proceedings, including resumed
business. Of the 97, nine had a subsequent floor visit. Of the 36,
four had a later visit on another date. Adding the visit for H.R. 978
brings the revised co-occurrence count to 1,177.

Table S4. Direct proceedings after a committee event using dates and times

| Congress | Both events | Definitely later | Unresolved order | No later visit |
|:---|---:|---:|---:|---:|
| 116th | 614 | 526 | 29 | 59 |
| 117th | 563 | 531 | 3 | 29 |
| 118th | 600 | 585 | 1 | 14 |
| **All** | **1,777** | **1,642** | **33** | **102** |

::: note
The table conditions on both events. Dates and times put 1,057–1,089
of 1,912 advanced bills in order in development and 585–586 of
1,202 in the 118th.
:::

A post-score check resolved 28 ties across the three Congresses
(24, 3 and 1). The House discharged committees by consent before
further action. For [H.R. 6322](https://www.govinfo.gov/content/pkg/GPO-HJOURNAL-2020/pdf/GPO-HJOURNAL-2020-2-1.pdf#page=522)
the Journal records the discharge. This raises the lower bounds to
1,084 and 586. The [rule on H.R. 21](https://www.govinfo.gov/content/pkg/BILLS-116hres5eh/html/BILLS-116hres5eh.htm)
leaves discharge timing unclear. Reports on H.R.
[1988](https://www.govinfo.gov/content/pkg/CRPT-116hrpt138/pdf/CRPT-116hrpt138-pt1.pdf#page=3),
[2480](https://www.govinfo.gov/content/pkg/CRPT-116hrpt74/pdf/CRPT-116hrpt74.pdf#page=30),
[2942](https://www.govinfo.gov/content/pkg/CRPT-116hrpt166/pdf/CRPT-116hrpt166-pt1.pdf#page=4) and
[3941](https://www.govinfo.gov/content/pkg/CRPT-116hrpt391/pdf/CRPT-116hrpt391.pdf#page=11)
give earlier vote dates but no filing times.

A reported clock can identify a second without ordering actions within
it. For 185 rows the disposition or effect supplies the only opening
reference. Seven other openings come from printed motions or renewals
at day precision. The remaining 2,256 have opening timestamps. Three
decisions cross midnight relative to the printed date. The ledger
retains both dates. A display tie never settles chronological order.

### Would another classification change the counts?

The unanswered [H.R. 18 discharge request](https://www.govinfo.gov/content/pkg/CREC-2021-07-21/pdf/CREC-2021-07-21-house.pdf#page=7)
came during [morning-hour debate](https://www.govinfo.gov/content/pkg/GPO-HJOURNAL-2021/pdf/GPO-HJOURNAL-2021.pdf#page=1181).
[Paragraph 5(e) of the January 4 order](https://www.govinfo.gov/content/pkg/CREC-2021-01-04/pdf/CREC-2021-01-04-house.pdf#page=25)
limited legislative business to filing privileged reports. Counting
the request would inflate access from 723 to 724 of 9,709.
Objections blocked one request to consider H.R. 4791 and four to
concur on H.R. 2157. None was a failed vote.

If the five open cases all passed, passage would rise from 2,156 to
2,161 of 29,335. Treating them as at-risk failures instead puts
returns between 8/28 and 13/28.
:::

::: page
## Which version of the bill?

Of 2,361 passage entries, 2,135 have an earlier publication listing,
205 a same-day listing and 21 no applicable listing. A listing alone
cannot establish the text of a motion. The reading file links 1,801
individual suspension printings, 172 group printings and eight returning
texts. For 366 rows the evidence identifies an output package only.
Four are components under H. Res. 1160 § 6. Ten lack a verified motion
body, comprising four failures, five open proceedings and a recommittal.

Table S5. Comparisons of the printed and engrossed texts

| Pair | N | Primary | Secondary only | Residual |
|:---|---:|---:|---:|---:|
| Individual passage to engrossment | 1,606 | 1,332 | 173 | 101 |
| Collective passage to engrossment | 172 | 144 | 17 | 11 |
| Vacated to collective printing | 172 | 170 | 0 | 2 |
| Withdrawal to renewal | 3 | 0 | 0 | 3 |
| Defeat to closed-rule return | 8 | 6 | 0 | 2 |

::: note
Rows overlap. The first two cover 1,778 successful suspension bills.
The last two residuals on return are confirmed wording changes.
A primary match retains the sequence of ASCII letters and digits after
Unicode NFKC normalization and lowercasing. A secondary match further
folds accents, some number words, headings and print artifacts.
:::

### Conflicts worth preserving

In the 117th, the [individual printing of H.R. 1877](https://www.govinfo.gov/content/pkg/CREC-2021-07-20/pdf/CREC-2021-07-20-house.pdf#page=14)
made consultation discretionary. The [group printing](https://www.govinfo.gov/content/pkg/CREC-2021-07-20/pdf/CREC-2021-07-20-house.pdf#page=47)
made it mandatory. The introduced text matches the latter.
[H. Res. 535 § 7(b)](https://www.govinfo.gov/content/pkg/BILLS-117hres535eh/html/BILLS-117hres535eh.htm)
refers to the form originally offered. The [engrossed text](https://www.govinfo.gov/content/pkg/BILLS-117hr1877eh/html/BILLS-117hr1877eh.htm)
also makes consultation discretionary. Inferring the governing version
from the last printing would obscure this conflict.

H.R. 4764 in the 116th and H.R. 935 in the 117th each have an earlier
posting matching the engrossment and a later posting matching the
printed motion. The differences involve reporting requirements in one
case and 2020 versus 2021 and a cross-reference in the other.
Neither the time of a posting nor the tally establishes what each
member read.
:::

::: page
## Reconstructing the eight second chances

Table S6. The two floor texts and the order governing the second vote

| H.R. | Congress | First printing | Return printing | H. Res. and section | Days between votes |
|:---|---:|---:|---:|:---|---:|
| 549 | 116 | [H7211](https://www.govinfo.gov/content/pkg/CREC-2019-07-23/pdf/CREC-2019-07-23-house.pdf#page=49) | [H7409](https://www.govinfo.gov/content/pkg/CREC-2019-07-25/pdf/CREC-2019-07-25-house.pdf#page=29) | [519 § 2](https://www.govinfo.gov/content/pkg/BILLS-116hres519eh/html/BILLS-116hres519eh.htm) | 2 |
| 239 | 117 | [H2774](https://www.govinfo.gov/content/pkg/CREC-2021-06-15/pdf/CREC-2021-06-15-house.pdf#page=26) | [H3094](https://www.govinfo.gov/content/pkg/CREC-2021-06-24/pdf/CREC-2021-06-24-house.pdf#page=10) | [486 § 5](https://www.govinfo.gov/content/pkg/BILLS-117hres486eh/html/BILLS-117hres486eh.htm) | 9 |
| 1443 | 117 | [H2787](https://www.govinfo.gov/content/pkg/CREC-2021-06-15/pdf/CREC-2021-06-15-house.pdf#page=39) | [H3098](https://www.govinfo.gov/content/pkg/CREC-2021-06-24/pdf/CREC-2021-06-24-house.pdf#page=14) | [486 § 6](https://www.govinfo.gov/content/pkg/BILLS-117hres486eh/html/BILLS-117hres486eh.htm) | 9 |
| 1629 | 117 | [H2181](https://www.govinfo.gov/content/pkg/CREC-2021-05-11/pdf/CREC-2021-05-11-house.pdf#page=25) | [H2561](https://www.govinfo.gov/content/pkg/CREC-2021-05-19/pdf/CREC-2021-05-19-house.pdf#page=17) | [403 § 1](https://www.govinfo.gov/content/pkg/BILLS-117hres403eh/html/BILLS-117hres403eh.htm) | 8 |
| 2116 | 117 | [H1160](https://www.govinfo.gov/content/pkg/CREC-2022-02-28/pdf/CREC-2022-02-28-house.pdf#page=10) | [H3833](https://www.govinfo.gov/content/pkg/CREC-2022-03-18/pdf/CREC-2022-03-18-house.pdf#page=3) | [979 § 2](https://www.govinfo.gov/content/pkg/BILLS-117hres979eh/html/BILLS-117hres979eh.htm) | 18 |
| 6531 | 117 | [H4761](https://www.govinfo.gov/content/pkg/CREC-2022-05-10/pdf/CREC-2022-05-10-house.pdf#page=37) | [H5087](https://www.govinfo.gov/content/pkg/CREC-2022-05-17/pdf/CREC-2022-05-17-house.pdf#page=77) | [1119 § 1](https://www.govinfo.gov/content/pkg/BILLS-117hres1119eh/html/BILLS-117hres1119eh.htm) | 7 |
| 6538 | 117 | [H5701](https://www.govinfo.gov/content/pkg/CREC-2022-06-21/pdf/CREC-2022-06-21-house.pdf#page=15) | [H5993](https://www.govinfo.gov/content/pkg/CREC-2022-07-13/pdf/CREC-2022-07-13-house.pdf#page=15) | [1224 § 8](https://www.govinfo.gov/content/pkg/BILLS-117hres1224eh/html/BILLS-117hres1224eh.htm) | 21 |
| 9495 | 118 | [H5931](https://www.govinfo.gov/content/pkg/CREC-2024-11-12/pdf/CREC-2024-11-12-house.pdf#page=15) | [H6159](https://www.govinfo.gov/content/pkg/CREC-2024-11-21/pdf/CREC-2024-11-21-house.pdf#page=3) | [1576 § 2](https://www.govinfo.gov/content/pkg/BILLS-118hres1576eh/html/BILLS-118hres1576eh.htm) | 9 |

::: note
Page links open the daily Record at the printing. The interval uses Clerk
decision dates. The renewed text of H.R. 6531, for example, was printed
May 17, 2022 and decided May 18. H.R. 9495 was an exposed fixture.
H.R. 6531 came from the full census. Six others came from the review
of mixed labels, including H.R. 6538 from the initial pilot.
:::

The eight second votes occurred 2 to 21 days after the initial
defeats. Each of the returning bills had an initial majority. On the
first question, a two-thirds requirement is satisfied when yeas are
at least twice nays. On the second question, majority requires more
yeas than nays. Present votes are outside the two counts. This comparison
holds tallies fixed and assumes a quorum.

### Matching the people who voted

Within each pair we join on the Clerk's member identifier. We reject
duplicates and use the union of both rosters. Five states appear on
each axis of the transition matrix. They distinguish yes, no, present,
not voting and absent from the listed roster. Row and column sums
reproduce the yes, no and present totals on both rolls. The number
casting yes or no twice ranges from 380 to 424.

For H.R. 2116 the tally of 235 yeas was unchanged. One member switched
from yes to no. Three entered the yes column from outside binary voting
and two left it that way. A constant count thus need not imply a constant
coalition. The public table retains all 25 cells in each pair, including
zeros, without publishing a member profile.
:::

::: page
## Amendment rights, amendments and votes

The bill records contain 2,433 distinct H.Amdt. entries on 290 bills.
We classify 2,067 as individual floor entries, 176 as en bloc, 168 as
rule effects, 12 as consent, seven as instructions and three as title
amendments. Group descriptions can be incomplete. Among 103 entries
on closed considerations, 98 reflect rule effects, two instructions
and three title amendments. Counting entries as opportunities for a
separate floor amendment would misclassify all 103.

Table S7. Four initial defeats followed by fresh votes in the 118th

| H.R. | Year | Rolls | Committee of the Whole | House | Record |
|:---|---:|:---|---:|---:|:---|
| 2670 | 2023 | 311, 312 | 216–216 | 214–213 | H3563 |
| 4394 | 2023 | 549, 550 | 208–209 | 207–204 | H5146 |
| 8070 | 2024 | 266, 267 | 212–212 | 211–208 | H4041 |
| 8752 | 2024 | 290, 291 | 206–208 | 204–203 | H4212 |

::: note
These are amendment questions. Under [Rule XVIII, clause 6(h)](https://rules.house.gov/sites/evo-subsites/republicans-rules.house.gov/files/documents/118/Additional%20Items/118-House-Rules-Clerk-v2.pdf#page=37),
decisive votes by Delegates or the Resident Commissioner led to a new
House vote. Participation by other members changed in two pairs.
:::

### The cost of joining on the wrong number

We matched 1,082 final amendment rolls by year and roll, verifying the
date, subject, counts and outcome. Adding the four earlier questions in
Table S7 yields 1,086. An exploratory match on Congress, bill and local
amendment number recovered 825 final rolls. It selected 156 wrong rolls,
including 79 with the opposite result, left five ambiguous and 88
unmatched, and lacked eight usable inputs. Adding date reduced wrong
links to 147 without improving the count of correct links.

Of 2,433 last-action clocks, 2,428 fall in the original windows. Two
missing dates correspond to substitutes and three later entries concern
titles. They can be linked by the proceedings with the clock discrepancies
intact. The measured timing coverage is therefore 99.79%, even though
all five exceptional entries now have substantive links.
:::

::: page
## The fixed benchmark and the new model

The original H.R. calibration pools 18,771 introductions in the first
two Congresses. It minimizes the sum of squared errors for floor access
and special-only, suspension-only, mixed and other shares, each divided
before squaring by 0.015, 0.040, 0.050, 0.020 and 0.030 respectively.
The selected calendar, special and suspension parameters are 0.680,
0.475 and 0.750. The last is at the upper grid boundary. The same triple
won 16 of 20 leave-one-seed-out fits. The ordered grid shares worlds
but its random stream depends on candidate position. Moving a candidate
to its own development run need not reproduce its grid score.

Table S8. Original 118th checks at full selection, rounded for display

| Target | Observed | Model | Error magnitude | Limit | Result |
|:---|---:|---:|---:|---:|:---|
| Committee advancement | 0.11378 | 0.10753 | 0.00625 | 0.020 | Pass |
| Floor access | 0.06399 | 0.06281 | 0.00119 | 0.020 | Pass |
| Restrictive share | 0.99259 | 1.00000 | 0.00741 | 0.020 | Pass |
| Four-route TV | 0.00000 | 0.11047 | 0.11047 | 0.100 | Fail |

::: note
The first two rates use all introductions. The restrictive target counts
134 of 135 distinct bills with adopted grants, including four with no
observed visit. Among the 131 with visits the count is 130. The model
applies a fixed closure test to its special-route bills. The route
distribution covers 676 bills. Mean seed-specific TV is 0.12360
(SD 0.02763). The historical check instead scores the pooled simulated
distribution. Restrictiveness and routing are properties of the
scheduling labels in this benchmark.
:::

### Stage rates in the new comparison

For each outcome use (cell events + m × pooled rate) / (cell size + m).
The prior mass m is 40 for access, 20 for first procedure, 10 for first
disposition and subsequent route combinations, and 5 for returns and
completion. Condition on first route after that route has been assigned.
An empty route falls back to the pooled stage. An unsupported required
stage cannot yield a score.

Conditional on access and first route, add the probabilities of immediate
passage, recovery through a return after defeat, and later passage after a
nonfinal disposition. Average across first routes and multiply by access
for eventual passage per introduction.
:::

::: page
## Sensitivity of the retrospective comparison

For a fixed prediction, reallocate a single observed case from each
nonempty category to every other category, retaining the original as an
option. This describes the granularity of the score. The exercise neither
refits the model nor treats coding differences as independent random errors.

Table S9. Ranges after one reassignment in the 118th

| Target | Previous | Pooled | Sequential |
|:---|---:|---:|---:|
| First route | 0.04560–0.04856 | 0.06358–0.06654 | 0.05948–0.06244 |
| Any direct route | 0.04679–0.04975 | 0.06395–0.06691 | 0.05998–0.06294 |
| Return | 0.59615–0.75000 | 0.54615–0.70000 | 0.54519–0.69904 |

::: note
Conditional route distributions use 676 bills. Return uses 13 failed
passage votes. There were no terminal exclusions. Changing the risk
set is a separate sensitivity. If all four open 118th proceedings
became failures with remaining risk time, the observed return rate
would range from 1/17 to 5/17.
:::

**Changed input.** Before adding H.R. 978, the first-route errors on
the 118th were 0.04688, 0.06497 and 0.06085 in column order.
The revised scores are 0.04708, 0.06506 and 0.06096. The added 117th
observation changes the training counts. It never enters the 118th
denominator. It also leaves the original simulator comparison intact.

**Changed target.** Counting procedure on carrier resolutions gives
0.04679, 0.06395 and 0.05998. Limiting any use to passage gives the same
errors as first procedure at the displayed precision, even though the
categories differ. The observed bill counts for the four direct cells
are 128 special only, 543 suspension only, four mixed and one other.

### A separate future endpoint

The 119th is potentially exposed and excluded. A conditional protocol
reserves the 120th subject to a fresh exposure audit. It uses the first
complete snapshot on or after April 3, 2029 and the sealed first-edition
training panel. For conditional first-route TV it requires at most 0.05
and an improvement of at least 0.01 over 118th shares. Unresolved access
or first route makes the test inconclusive. The margins were chosen
after observing the 118th. No prospective score is available.
:::

::: page
## Paired interventions and uncertainty

The Java 21 trial generates two parties with polarization 0.76, loyalty
0.74, lobbying susceptibility 0.48, constituency sensitivity 0.62 and
compromise culture 0.46. Individual and party positions contribute changes
in negative squared distance to the voting score. Other terms capture
support, lobbying, compromise and reputation. The standard weights are
1.45, 0.85, 0.95, 0.55, 0.75 and 0.55 in that order. The model adds
Gaussian noise with scale 0.25, bounds the score to ±12 and draws a
binary vote from its logistic probability.

The amendment ballot compares the alternative to the original.
The passage ballots compare each potential text to the initial policy.
Every potential tally uses a draw block indexed by seed, proposal, stage
and member. The same block applies to both texts at a given stage.
Adoption ends the sequence. A failed return cannot trigger another vote.

Table S10. Paired factorial effects on passage, percentage points

| Contrast | Effect | Lower | Upper | Seed SD |
|:---|---:|---:|---:|---:|
| T | −16.58 | −18.41 | −14.76 | 4.67 |
| A | +17.59 | +15.77 | +19.42 | 4.56 |
| R | +16.68 | +14.85 | +18.50 | 4.83 |
| T × A | −10.58 | −12.41 | −8.76 | 4.13 |
| T × R | +22.13 | +20.30 | +23.95 | 8.07 |
| A × R | +10.90 | +9.07 | +12.72 | 3.69 |
| T × A × R | +15.75 | +13.93 | +17.57 | 5.81 |

::: note
T raises the threshold, A permits the amendment and R supplies a return.
Contrasts take differences across the stated switches and average over the others.
The SD measures dispersion across 80 worlds. Limits are simultaneous
across the seven contrasts under the reference generator and fresh draws.
:::

For each of 4,999 resamples of 80 whole worlds with replacement,
recompute all seven means and take the largest absolute departure from
the original means. Add and subtract the empirical 95th percentile of
those maxima, 1.823 percentage points. The Python random seed is 280117.
Every paired world contributes all eight assignments. Independent units
for this calculation are worlds, not proposals or votes.
:::

::: page
## What the synthetic comparisons hold fixed

The experiment uses seeds 2026122801 through 2026122880 in each
profile. Reusing the seeds facilitates matched comparisons. The four
profiles do not supply 320 independent draws of the reference process.

Table S11. Generator and shock sensitivity, percentage points

| Profile | Return draw | T | A | R | T × R |
|:---|:---|---:|---:|---:|---:|
| Reference | Fresh | −16.58 | +17.59 | +16.68 | +22.13 |
| Reference | Reused | −13.82 | +16.76 | +13.82 | +27.65 |
| Polarized | Fresh | −15.31 | +16.08 | +15.36 | +19.66 |
| Polarized | Reused | −12.57 | +15.42 | +12.57 | +25.14 |
| Concentrated harm | Fresh | −32.14 | +28.56 | +31.46 | +44.99 |
| Concentrated harm | Reused | −27.32 | +28.21 | +27.32 | +54.64 |
| Compromise dilution | Fresh | −11.48 | +19.99 | +11.05 | +9.80 |
| Compromise dilution | Reused | −8.19 | +18.13 | +8.19 | +16.39 |

::: note
Each profile has 4,800 proposals. The polarized version raises
polarization and party loyalty to 0.94 and 0.90. The last two versions
change proposal generation one at a time. The full seven contrasts,
all switch pairs and proposal tallies are in the replication files.
:::

### Mechanical constraints

With fixed text, fixed ballots and no return, a higher threshold can
only remove winners. A second opportunity cannot turn a first success
into failure. These directional restrictions hold proposal by proposal.
With shocks reused and a majority return, all threshold assignments
yield identical final winners conditional on the amendment switch.
The equal magnitudes of T and R in those rows follow algebraically.

Amendment changes location while holding generated valuation fields
constant. A preference for moderation enters the voting score. The
increase in passage thus depends on both the menu of amendments and the
voting rule. A median-directed option available on every proposal and
an automatic retry for every defeat differ from the selective procedures
documented in the House.
:::

::: page
## Rebuilding and interpreting the files

From the extracted replication root, run `python3 verify.py`, then
`make check` and `make rebuild` with Java 21, Python 3.11 or newer and
Make. The offline path replays the temporal test, the documented linkage
decisions, both scoring editions, the Java trial and an independent
Python reconstruction of the eight assignments. It compares the
analytical outputs with the archived versions. Run the verifier again
after rebuilding.

### Historical selection

The optional `ordered-grid` target in the study directory recomputes
the development choice. Use 1,161,170,001 + 104,729 × i for i from 0 to
19 and 12 runs per seed. Preserve the candidate order, including
zero-based index 968 for the selected triple. The historical temporal
test uses that triple alone, 1,180,000,001 + 130,363 × i for i from
0 to 29 and 20 runs per seed. Each run draws 60 proposals.

### Reading the archive

* **Denominators.** Start in `corrected/bill-outcomes.jsonl.gz` for
  all introductions. Use `corrected/reading.csv` for the questions,
  authorities, evidence and next attempts. Join to the ledger by the
  full key. Blank means unavailable or inapplicable.
* **Evidence.** The source inventories include URLs and SHA-256 values.
  The separate official-input archive supplies the BillStatus archives,
  Clerk XML and surveys. Full Record PDFs and third-party roll indexes
  remain with their providers. The analytical rebuild uses preserved
  extractions. Recollection is a separate check.
* **Manuscript.** The study's `paper-check` target recompiles the
  documents, compares the figure, HTML and PDF text, and checks the
  tables against their inputs. Rendering dependencies and versions are
  in `reproduction.md`. The HTML editions include navigation, explicit
  table headers and an embedded figure in the article.

The analysis uses public proceedings and synthetic decisions. OpenAI
Codex assisted with extraction, coding, comparisons, writing and checks.
The file manifests verify retained bytes. They cannot certify author
approval, the interpretation of ambiguous text or unrestricted rights
to redistribute underlying material.
:::
