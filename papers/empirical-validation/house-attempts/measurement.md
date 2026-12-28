# When the same number of mixed bills names a different set

This is an explanatory comparison after both rounds of scoring. We
had already seen the histories and errors, including the example of
H.R. 1. No predictor or prospective criterion uses these diagnostics.

[Membership](corrected/membership.csv) includes the 47 bills with a change
in access or category and the 14 with a mixed label under both definitions.
The original mixed label combined a special-rule grant with a suspension
marker. A **direct mixed history** requires actual use of both procedures
on the bill, including a later concurrence or conference question. In the
last column both procedures concern passage.

| Congress | Original mixed | Direct mixed | In both sets | Mixed on passage alone |
|---|---:|---:|---:|---:|
| 116 | 17 | 11 | 3 | 1 |
| 117 | 21 | 13 | 8 | 6 |
| 118 | 4 | 4 | 3 | 1 |
| All | 42 | 28 | 14 | 8 |

Of the 28 direct combinations, 13 began with suspension and later had a
special-rule concurrence. Six went in the other direction on concurrence,
and one had a subsequent suspension vote on a conference report. The other
eight were passage defeats followed by a new attempt. Every one of those
eight used suspension first and then a closed rule. This coincidence of
the two passage procedures and return after failure is an empirical
result for the three Congresses. In general a withdrawn motion can also be
followed by a different route.

## All 47 changes

1. **29 rule descriptions.** Each of these H.R. histories has two old
   phrase matches about the **same order**, one report and one floor note.
   None establishes a suspension attempt on that bill. Twenty-seven move
   from mixed to special only. Another two move from suspension only to
   special only because their passage authorities were also absent from
   the old grant join (117th H.R. 3755 and 4445).
2. **One Senate action.** H.R. 4366 (118th) leaves the direct mixed set.
   It remains mixed when carrier procedures count. That finding rests on
   H. Res. 1061, independently of the original Senate reference.
3. **13 later concurrence proceedings.** The first route was suspension.
   A special rule subsequently governed the motion on a Senate change.
   These enter the direct mixed set but have only one passage route.
4. **Three other passage authorities.** H.R. 21 (116th) and H.R. 7309
   (117th) move from other to special. H.R. 6531 (117th) adds the special
   rule on its return. Six additional operative links in the
   [grant comparison](results/grant-audit.csv) include the two joint
   errors in item 1 and a further link on H.R. 3684 that leaves its route
   category unchanged.
5. **One withdrawal.** H.R. 978 in the 117th gains access under suspension
   and has no passage decision.

The 118th has only two changes. H.R. 5009 passed by voice under suspension
on [February 5, 2024](https://www.govinfo.gov/content/pkg/CREC-2024-02-05/pdf/CREC-2024-02-05-house.pdf#page=16).
[H. Res. 1612, § 3](https://www.govinfo.gov/content/pkg/BILLS-118hres1612eh/html/BILLS-118hres1612eh.htm)
supplied the authority for [roll 500](https://clerk.house.gov/evs/2024/roll500.xml)
on concurrence with an amendment on December 11. It replaces H.R. 4366
in the direct mixed set. The change moves only 1/676 of the overall
four-way mass (one fewer suspension only, one more special only).
Two of 676 bill identities change category. The mixed count alone would
show zero change.

## A narrow diagnostic that worked

The [phrase audit](corrected/rule-phrases.csv) uses all 32 instances of
the H1L210 report code with suspension wording in the historical action extract.
The companion H8D000 note refers to an order whose suspension provision
is separate from the bill-specific grant. Of these 32, three also have
separate, independently identified suspension motions. All three failed
and returned. Excluding every bill with a rule description would discard
real attempts. Instead, attach the suspension language to its own subject.

* In [H. Res. 172 (116th)](https://www.govinfo.gov/content/pkg/BILLS-116hres172eh/html/BILLS-116hres172eh.htm)
  § 1 governs H.R. 1. Section 5 permits suspension motions during a date
  window. In [H. Res. 476](https://www.govinfo.gov/content/pkg/BILLS-116hres476eh/html/BILLS-116hres476eh.htm)
  § 6 names H.R. 1327. Its presence in the history of H.R. 2500 does
  not turn the latter into a suspension bill.
* [H. Res. 1191 (117th)](https://www.govinfo.gov/content/pkg/BILLS-117hres1191eh/html/BILLS-117hres1191eh.htm)
  § 9 extends the postponement window. Three bills separately governed
  by that order have the suspension phrase in their histories.

Across 29,335 introductions the old action extract contains suspension
phrases on 1,835 bills. Direct suspension use is observed on 1,805. The
30 differences are the 29 rule descriptions and one Senate action above.
The lone withdrawn case H.R. 978 is visible in the text of a consent
request even though the old access variable is zero.

By contrast the H30300 row within the same suspension extract recovers
the exact set of 1,797 bills with a **decided suspension passage**.
That one code misses the withdrawal and seven bills whose only direct
suspension concerned concurrence or conference action. It also cannot
count repeated motions or identify a later text. Use the simple screen
when this restricted population is the research target and check its
coverage again before transferring it. The [complete set comparisons](corrected/membership-counts.csv)
include true absences relative to the ledger for each screen and target.

These discrepancies measure disagreement between operational definitions
and sources. Grant coverage, any direct use, first use and passage
reconsideration answer different questions. The comparisons do not
estimate a universal annotation error rate.

## Morning-hour debate

A post-score check on December 28, 2026 separates an unanswered
request from an open proceeding. Representative Smucker asked to
discharge three committees from H.R. 18 on [July 21, 2021, H3765](https://www.govinfo.gov/content/pkg/CREC-2021-07-21/pdf/CREC-2021-07-21-house.pdf#page=7).
His speech continues before the chair recognizes Representative Cline
on H3766. The absence of a printed response is real. Two additional
records resolve the floor-access decision.

1. [H3759](https://www.govinfo.gov/content/pkg/CREC-2021-07-21/pdf/CREC-2021-07-21-house.pdf#page=1)
   opens morning-hour debate under the January 4 order. The [House
   Journal, sections 94.1–94.2, pp. 1178–1179](https://www.govinfo.gov/content/pkg/GPO-HJOURNAL-2021/pdf/GPO-HJOURNAL-2021.pdf#page=1181)
   records morning-hour debate before the 11:04 a.m. recess.
2. The House agreed to the [January 4 order, paragraph 5(e), H37](https://www.govinfo.gov/content/pkg/CREC-2021-01-04/pdf/CREC-2021-01-04-house.pdf#page=25)
   by unanimous consent for the first session. It limited legislative
   business during this period to filing privileged reports. A discharge
   request was outside that scope. Neither recognition for consideration
   nor a question on passage appears in the record.

The [reverse search](data/coverage/outside-windows.csv) retains
`no_reply_before_next_speech` as a transcription finding. The bill
remains outside the direct-access count and the return risk set.
The [preexisting sensitivity rows](corrected/bounds.csv) that
admit this request or assign it a route quantify the effect of one false
positive. The procedure supports 723, not 724, of 9,709 introductions.
No ledger row, forecast or prospective specification changed.
The [issue inventory](data/coverage/issue-inventory.csv) pins both
Record files. The [Journal check](data/coverage/journal-checks.csv)
for H.R. 978 pins the same 2021 annual volume.
