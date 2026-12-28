# When House bills return to the floor

::: subtitle
Measuring procedural choice in the 116th–118th Congresses
:::

::: abstract
**Abstract.** Does a bill associated with two floor procedures receive two
chances to pass? We link actions, adopted orders, printed proceedings and
votes for 29,335 House bills introduced in three Congresses. A bill-level
screen identifies 42 bills associated with both suspension and a special
rule. Only seven received passage attempts by both routes. The screen also
misses an eighth case. For a narrower question, one action code identifies the
exact set of 1,797 bills with decided suspension passage motions. Among
19 suspension defeats, eight bills returned and passed under closed rules.
Six returned with matching normalized text. Seven passed with tallies
still short of two thirds. In a retrospective comparison on the 118th
Congress, the previous Congress's first-procedure shares outperform a
sequential forecast. A separate paired simulation shows how nearly equal
passage rates can conceal different winning proposals. Research on agenda
access, procedural choice and legislative success calls for different
units of observation.
:::

## The same count, different bills

Four bills in the 118th Congress appear to have used both suspension
and a special rule in the House agenda-control benchmark preserved
in the replication archive. Four also qualify
when we require direct evidence of both procedures in the House. The
counts agree. One bill leaves the set and another takes its place.
Only **one** of the four received a second chance at passage after defeat.

That bill, H.R. 9495, lost with 256 yeas on November 12, 2024. It won
with 219 nine days later. The House had changed the threshold and the
text. The two recorded votes show who changed position, yet they cannot
tell us how the same members would have voted on the original proposal
under the second rule.

We ask three questions. Which floor events survive aggregation to the
bill? Does distinguishing the steps improve an exposed historical
prediction? In a controlled simulation, which proposals win when the
first threshold, amendment opportunity or right to return changes?
Only the last comparison holds proposals, preferences and shocks fixed.

::: page
## Selection precedes the vote

Suspension ordinarily combines an up-or-down decision with a two-thirds
requirement and no separate opportunity to amend the motion on the floor.
A special rule can prescribe a substitute, delimit amendments and provide
a route to a majority vote. A recorded majority on a failed suspension
illustrates the arithmetic. It says little about the availability of a
second route.

Bussing (2021) finds that vulnerable majority incumbents disproportionately
benefit from the suspension agenda. Bussing and Treul (2022) associate
minority opposition in committee with lower chances of floor consideration.
A sample of successful final votes therefore conditions on choices that
are themselves of interest. The recording decision creates further
selection. Clinton and Lapinski (2008) document the distance between the
set of public laws and the roll-call record. Ainsley et al. (2020) show
why even readily available roll calls can form a selective sample.

### Permission, exercise and policy

Dion and Huber (1996) connect restrictive rule assignments to relative
preferences on the floor and in committees. The comparison with an
informational account varies by Congress. The ensuing exchange turns on
both specification and what the predictor identifies (Dion and Huber
1997, Krehbiel 1997). Monroe and Robinson (2008) find evidence of
majority-favoring outcomes in final-passage cut points. Lynch, Madonna
and Roberts (2016) find mixed support for concessions to moderates in the
choice of amendments. A rule, an amendment opportunity and a change to
the text warrant separate observations.

Linked congressional data facilitate comparisons across documents
(Delano, Rudkin and Kim 2025). Text reuse can reveal a proposal's
survival in another bill (Wilkerson, Smith and Stramp 2015, Casas, Denny
and Wilkerson 2020). Here we follow the opposite problem. The **bill
identifier stays fixed** while the question, threshold or policy changes.

Hudiburg (2022, 2025a, 2025b) already counts suspension defeats and bills
that subsequently pass under special rules. We use these counts as a
benchmark, link the individual motions to text and member votes, and
measure which inferences change when a researcher starts with the bill,
the first question or the full sequence of decisions.
:::

::: page
## From introductions to questions

The frame comprises 29,335 H.R. measures in the 116th, 117th and 118th
Congresses. We use each bill's congressional identifier and close the
history at the end of its Congress. A **direct passage attempt** begins
with substantive consideration or a motion to pass. Postponement,
resumed debate and a deferred vote can belong to one attempt. A new
motion after withdrawal or defeat starts another. A direct decision
on a Senate change or conference report enters the subsequent history.

A 20-bill development sample fixed by hash and stratum supplied the
initial tests. We expanded to all 38 bills originally marked mixed in the
first two Congresses, keeping two known examples from the 118th outside
the sample. We fixed the coding rules before the remaining census.
We report the later discovery of a withdrawal separately. All frequencies
below use the full frame.

Table 1. From bills to attempts and back to bills

| Congress | Introduced | Direct access | Passage rows | Failed votes | Returns | Bills passed |
|:---|---:|---:|---:|---:|---:|---:|
| 116th | 9,062 | 778 | 781 | 2 | 1 | 777 |
| 117th | 9,709 | 723 | 901 | 8 | 6 | 719 |
| 118th | 10,564 | 676 | 679 | 13 | 1 | 660 |
| **Total** | **29,335** | **2,177** | **2,361** | **23** | **8** | **2,156** |

::: note
Access and passage count distinct bills. Passage rows count a collective
motion once for each included H.R. passage item. Returns follow a failed
vote while a later House passage business day remains in that Congress.
All 23 failures meet this condition. Five open proceedings lack a final
passage decision.
:::

### A collective motion has a different denominator

In the 117th, 172 individual proceedings were vacated and the same bills
advanced on collective motions. Seventeen collective rolls covered 191
items. Two involved H.R. concurrence, nine involved Senate bills and
eight involved House resolutions. The remaining 172 passage items
each have a result but share their vote with the rest of the group.
Assigning the collective tally to every bill would manufacture individual
support data.

Across all three Congresses the passage rows include 910 individual
recorded votes, 1,041 voice votes and 56 consent decisions. Adding
172 collective passage items yields 2,179 decisions, of which 23
failed. The remaining 182 rows record vacatur, withdrawal, recommittal
without passage or an open proceeding.
:::

::: page
## How a bill acquires a second procedure

The original screen combined a special-rule grant with a suspension
marker in the bill history. We ask two narrower questions. Were both
procedures **used directly**, including decisions on Senate changes and
conference reports? Were both used **for passage**? Orders that give a
bill legal effect through another vote enter a separate carrier series.

Table 2. Agreement in the identities of mixed-route bills

| Congress | Original | Both used directly | In both sets | Both for passage |
|:---|---:|---:|---:|---:|
| 116th | 17 | 11 | 3 | 1 |
| 117th | 21 | 13 | 8 | 6 |
| 118th | 4 | 4 | 3 | 1 |
| **Total** | **42** | **28** | **14** | **8** |

::: note
The intersection in column four compares the two preceding columns.
Seven of the eight passage cases occur in the original 42. Adding
H.R. 6531 in the 117th completes the set.
:::

### Twenty-eight direct combinations

Thirteen bills passed under suspension before a special rule governed
concurrence. Six went in the other direction on concurrence and one
went from a special rule to suspension on a conference report. Only the
remaining eight had both passage routes. In these Congresses each such
bill first failed under suspension and later passed under a closed
rule. That equivalence is contingent. A withdrawal and renewed motion
could also put two procedures in a bill's passage history.

### Twenty-eight original labels drop out

Twenty-seven bills inherited suspension language from a description of
an order that also made the bill eligible for consideration. For example,
§ 1 of [H. Res. 172](https://www.govinfo.gov/content/pkg/BILLS-116hres172eh/html/BILLS-116hres172eh.htm)
governed H.R. 1 in the 116th. Section 5 addressed suspension business
separately. The bill record repeated the language in a report entry and
a floor summary. Two mentions of one order provide no second motion.

The remaining case, H.R. 4366, illustrates why even a correct link to a
bill can attach the wrong chamber's action or another measure's vote.
The next comparison follows that bill and the one taking its place in
the 118th.
:::

::: page
## The exchange hidden by an unchanged count

Table 3. The five bills in either 118th mixed set

| H.R. | Original | Direct | Sequence of House actions |
|:---|:---|:---|:---|
| 2670 | Yes | Yes | Special rule, suspension on conference report |
| 3935 | Yes | Yes | Special rule, suspension on concurrence |
| 4366 | Yes | No | Special rule, concurrence through a resolution |
| 5009 | No | Yes | Suspension, special rule on concurrence |
| 9495 | Yes | Yes | Suspension defeat, special rule for passage |

**H.R. 4366.** The House passed the bill on [July 27, 2023](https://clerk.house.gov/evs/2023/roll380.xml).
The [November 1 entry](https://www.govinfo.gov/bulkdata/BILLSTATUS/118/hr/BILLSTATUS-118hr4366.xml)
about suspension records a moot reconsideration motion in the Senate
involving amendment 1092. On March 6, 2024, the House used suspension to adopt
[H. Res. 1061](https://www.govinfo.gov/content/pkg/BILLS-118hres1061eh/html/BILLS-118hres1061eh.htm).
Section 1 deemed the House to have concurred with a further amendment.
The [339–85 vote](https://clerk.house.gov/evs/2024/roll064.xml)
was on the resolution. The legal effect belongs in the bill's history,
the tally on the resolution. Counting carrier procedures restores the
mixed label for an entirely different reason.

**H.R. 5009.** The House passed this bill under suspension on
[February 5, 2024](https://www.govinfo.gov/content/pkg/CREC-2024-02-05/pdf/CREC-2024-02-05-house.pdf#page=16).
Section 3 of [H. Res. 1612](https://www.govinfo.gov/content/pkg/BILLS-118hres1612eh/html/BILLS-118hres1612eh.htm)
later authorized a direct motion on the Senate amendment. The House
[decided that question](https://clerk.house.gov/evs/2024/roll500.xml)
on December 11. It used both procedures without retrying passage.

### Where a single code suffices

The BillStatus code **H30300** in the suspension extract retrieves
all 1,797 bills with a decided suspension passage motion, with zero extra
bills in this frame. The counts in the three CRS reports agree exactly.
The code misses seven bills that used suspension only on later questions
and one bill with an initial motion but no decision.

The exception surfaced **after scoring**. H.R. 978 in the 117th appears
in a [July 26 motion](https://www.govinfo.gov/content/pkg/CREC-2021-07-26/pdf/CREC-2021-07-26-house.pdf#page=30)
and a [September 29 withdrawal](https://www.govinfo.gov/content/pkg/CREC-2021-09-29/pdf/CREC-2021-09-29-house.pdf#page=41).
It raises the number of bills first attempted under suspension to
1,798. Both the initial and expanded results are retained.
:::

::: page
## Eight defeats followed by passage

Sixteen of the 19 suspension defeats had more yeas than nays.
Eight of those sixteen returned. All eight passed. None of the three
remaining suspension defeats or four majority defeats returned.
Reading only the winning roll would erase both the prior loss and
the selection of which bills to bring back.

Table 4. Passage tallies and changes in the yes column

| H.R. | First vote | Return vote | To yes | To no | Other net | Text |
|:---|---:|---:|---:|---:|---:|:---|
| 549 | [268–154](https://clerk.house.gov/evs/2019/roll498.xml) | [272–158](https://clerk.house.gov/evs/2019/roll514.xml) | 4 | 2 | +2 | Match |
| 239 | [240–188](https://clerk.house.gov/evs/2021/roll160.xml) | [245–181](https://clerk.house.gov/evs/2021/roll184.xml) | 5 | 1 | +1 | Match |
| 1443 | [248–177](https://clerk.house.gov/evs/2021/roll162.xml) | [252–176](https://clerk.house.gov/evs/2021/roll182.xml) | 2 | 0 | +2 | Match |
| 1629 | [250–168](https://clerk.house.gov/evs/2021/roll134.xml) | [402–23](https://clerk.house.gov/evs/2021/roll150.xml) | 145 | 0 | +7 | Match |
| 2116 | [235–188](https://clerk.house.gov/evs/2022/roll048.xml) | [235–189](https://clerk.house.gov/evs/2022/roll082.xml) | 0 | 1 | +1 | Match |
| 6531 | [262–156](https://clerk.house.gov/evs/2022/roll163.xml) | [258–165](https://clerk.house.gov/evs/2022/roll211.xml) | 2 | 12 | +6 | Changed |
| 6538 | [259–162](https://clerk.house.gov/evs/2022/roll289.xml) | [260–169](https://clerk.house.gov/evs/2022/roll307.xml) | 3 | 4 | +2 | Match |
| 9495 | [256–145](https://clerk.house.gov/evs/2024/roll458.xml) | [219–184](https://clerk.house.gov/evs/2024/roll477.xml) | 0 | 34 | −3 | Changed |

::: note
Clerk tallies are yeas–nays. H.R. 549 belongs to the 116th, H.R. 9495
to the 118th and the others to the 117th. Switches count members with
binary votes on both rolls. Other net measures entry into the yes column
from outside binary voting minus exit to those states. Text compares
normalized printed bodies. All return texts match their House engrossments
under that comparison.
:::

**Only H.R. 1629** cleared two thirds on return. Its text matched,
yet 145 members switched from no to yes. The reverse movement on
H.R. 9495 is also visible. Thirty-four switched from yes to no,
none switched the other way, eleven entered the yes column from
outside binary voting and fourteen left it that way.

[H.R. 9495](https://www.govinfo.gov/content/pkg/BILLS-118hres1576eh/html/BILLS-118hres1576eh.htm)
lost the special provision on interest on overpayments in proposed
§ 7511(c). [H.R. 6531](https://www.govinfo.gov/content/pkg/BILLS-117hres1119eh/html/BILLS-117hres1119eh.htm)
added a decennial census alternative when
the relevant American Community Survey data were unavailable. Both bills
lost yeas on return. Matching letters and digits can miss significant
punctuation, and an exact textual match cannot fix preferences or
participation. These eight comparisons do not identify how many bills
would have won had the first threshold been lower.
:::

::: page
## A retrospective test of first procedure

Our primary historical score is total variation in **first procedures**
among bills that received a direct attempt. We take half the sum of the
absolute differences between predicted and observed shares across
special rule, suspension and other. It is the fraction of probability
mass that must be moved to recover the observed distribution. On a
binary outcome the score reduces to absolute rate error.

The previous-Congress comparator carries the 117th shares forward.
The pooled comparator combines 116th and 117th observations on the
relevant denominator. A sequential model estimates access, first route,
first disposition and subsequent opportunities. At introduction it
uses only the sponsor's party relative to the opening majority and the
half-year of introduction. It shrinks each cell toward the corresponding
training distribution. For first procedure the prior has the weight
of 20 observations. The supplement specifies the other stages.

We average first-route predictions over the **observed eligible bills**.
Thus the test conditions on access. For returns the model also knows
the procedure of the failed vote. For access and passage it receives
the complete introduction mix. These are aggregate predictions.
Even an exact distribution could assign every rare event to the wrong
bill.

Table 5. First direct passage procedure in the 118th, percent of 676 bills

| Route | Observed | Previous | Pooled | Sequential |
|:---|---:|---:|---:|---:|
| Special rule | 19.23 | 14.52 | 12.72 | 13.13 |
| Suspension | 80.62 | 84.09 | 83.48 | 82.80 |
| Other | 0.15 | 1.38 | 3.80 | 4.06 |

::: note
Observed counts are 130, 545 and 1. Estimates are rounded only for
display. The older simulator does not produce an ordered first procedure.
:::

### A reversal across Congresses

On the 117th, using the 116th for training, sequential error was
0.04447 against 0.04658 for carried-forward shares. On the 118th,
sequential error rose to **0.06096** against **0.04708**. All three
predictors understated the special-rule share. Weighting the sequential
forecast by predicted access over all introductions increased the
error to 0.07102.

The 118th results were already known when the study began. The observed
reversal measures retrospective agreement across two transitions.
It supplies no sampling distribution for future Congresses.
:::

::: page
## Which benchmarks survive the new unit?

The original simulator made a single scheduling decision. It could
assign both route labels to an admitted bill without changing its inner
vote threshold or amendment rights. We preserve that benchmark, including
the selection over 1,445 candidate configurations, the 20 development
seeds and the 30 test seeds. The original route tolerance of 0.100 was
set after the shift in historical shares was visible.

Table 6. Error by target in the 118th Congress

| Target | Unit count | Previous | Pooled | Original | Sequential |
|:---|---:|---:|---:|---:|---:|
| Original four routes | 676 | 0.06876 | 0.08454 | 0.11047 | n/a |
| Senate fix only | 676 | 0.07024 | 0.08602 | 0.11195 | n/a |
| First route | 676 | 0.04708 | 0.06506 | n/a | 0.06096 |
| Any direct route | 676 | 0.04827 | 0.06543 | n/a | 0.06146 |
| Floor access | 10,564 | 0.01048 | 0.01597 | 0.00119 | 0.01488 |
| House passage | 10,564 | 0.01158 | 0.01722 | n/a | 0.01613 |
| Return after defeat | 13 | 0.67308 | 0.62308 | n/a | 0.62212 |

::: note
Lower is closer. The first four rows use total variation among eligible
bills. The last three use absolute error per introduction or per at-risk
failure. Any direct route distinguishes special only, suspension only,
both and neither. An unavailable target is marked n/a.
:::

The original simulator came closest on floor access. It passed the
checks for committee advancement, floor access and restrictive special
rules but missed the route tolerance. Moving
H.R. 4366 from mixed to special only increases the error. This single
chamber correction leaves all other assignments intact. Rebuilding
the routes from motions changes membership again.

Only one of 13 failures in the 118th led to a return, compared with
seven of ten in development. The sequential model predicted 69.90%
and the observed share was 7.69%. One reassignment changes the
observed rate by 7.69 percentage points, enough to dwarf the difference
between the pooled and sequential scores. Even that change leaves a
large error. The close floor access prediction in the original benchmark
offers little guidance about this rare transition.
:::

::: page
## A controlled comparison of floor rules

Historical votes cannot say which bills would have passed if the
procedure alone had changed. We make that comparison in a separate
synthetic experiment. Each of 80 generated worlds has 101 voters and
60 proposals. Every proposal reaches the floor against the world's
initial policy. Holding that policy fixed isolates the current decision
from earlier adoptions. The experiment omits agenda selection.

**T** raises first passage from 51 to 68 votes. **A** permits a majority
vote on a move halfway from the proposal toward the chamber median,
against the original text. **R** gives each defeat one majority vote on
the same floor text with fresh shocks. All arms use the same potential
ballots for every proposal, voter, text and stage. Public support, benefit
and harm scores remain fixed within proposal. The primary outcome is
final passage per submission.

Table 7. All eight rule combinations in the reference generator

| Active rules | Passed | Share | Extra votes | Benefit | Harm |
|:---|---:|---:|---:|---:|---:|
| None | 1,003 | 0.2090 | 0.000 | 0.137 | 0.044 |
| R | 1,200 | 0.2500 | 0.791 | 0.161 | 0.053 |
| A | 2,029 | 0.4227 | 1.000 | 0.252 | 0.104 |
| A, R | 2,371 | 0.4940 | 1.577 | 0.285 | 0.124 |
| T | 119 | 0.0248 | 0.000 | 0.018 | 0.005 |
| T, R | 1,000 | 0.2083 | 0.975 | 0.137 | 0.043 |
| T, A | 259 | 0.0540 | 1.000 | 0.038 | 0.012 |
| T, A, R | 2,041 | 0.4252 | 1.946 | 0.252 | 0.104 |

::: note
Per 4,800 paired submissions in each row. Extra votes count amendment
and return ballots per submission. Benefit and concentrated harm are
generated scores credited on passage and averaged over all submissions.
The two scales have no common welfare weight.
:::

### A difference of three bills hides 397 changes

Adding T and R together to the baseline changed the total from 1,003
to 1,000. Of the original winners, 200 lost. Another 197 won. When the
same shocks are reused, the second majority vote exactly restores the
baseline winners by construction. With fresh shocks the first vote
protects those who reach two thirds and subjects everyone else to a
new draw.
:::

::: page
## What makes a second chance consequential?

The value of a return depends on the first threshold. Without amendment,
the additional ballot rescued 197 proposals after a majority test and
881 after a two-thirds test. Under the higher threshold, even proposals
with majority support can reach the second ballot. Holding text and
preferences fixed therefore leaves a large interaction between the
threshold and the opportunity to return.

![Figure 1. The threshold lowers passage and the amendment and return switches raise it. The largest two-way interaction is threshold with return, +22.13 percentage points. The supplement gives all seven estimates and intervals.](figures/effects.svg)

::: note
Figure 1. Changes in passage per submission in percentage points.
Each main effect averages the four comparisons differing in one switch.
Interactions are differences of differences. Bars are simultaneous
95% intervals from 4,999 paired resamples of the 80 worlds.
They describe simulation variation under the reference specification.
:::

### Amendment changes both selection and text

Enabling A alone brought in 1,039 proposals and displaced 13.
Among proposals passing under both assignments, 932 passed with
different text. Public benefit rose from 0.137 to 0.252 per submission.
Concentrated harm rose from 0.044 to 0.104. Because both quantities
are fixed for each proposal, these changes come from the composition
of the winning set.

The three main directions recur under stronger polarization and loyalty,
concentrated harm and compromise dilution. The threshold-by-return
interaction ranges from 9.80 to 44.99 percentage points across those
generators. Giving every failure another vote is a design choice.
In the historical data most failures never returned.
:::

::: page
## What the evidence supports

**For a count of suspension decisions**, start with the narrow action code
and verify its coverage in the period of interest. It agreed with both the
ledger and the published counts in these Congresses. That result is a
useful limit on the additional work required to measure a simple outcome.

**For a study of access or repeat attempts**, retain the subject of the
question, its disposition and the subsequent action. A withdrawal can
establish access even when no final tally exists. A suspension vote on
a resolution can change the legal state of a bill without becoming a
second vote on the bill. A vote on a Senate change can use a second
procedure after the first passage already succeeded.

**For a study of policy**, compare the texts. Two of the eight returns
changed the printed proposal, and the largest increase in support
occurred with matching text. A design that treats procedure as the only
change would have to explain changes in participation and recorded
positions as well as the choice to return. These cases alone cannot
separate those mechanisms.

### Limits and the next test

We reconciled the status records with independent documentary streams,
including a reverse search of the Congressional Record. The streams
sometimes share source material. A single AI-assisted workflow made the
coding decisions, with no independent human agreement estimate.
Five proceedings have no terminal vote. Timestamps alone leave 33
committee and floor sequences unresolved. The proceedings settle 28.
In each, the House discharged a committee and then took further action.
That sequence cannot establish prior committee support. Five ties
remain. No bound detects a motion absent from every source.

The sequential forecast lost to a simple historical share on the primary
comparison. Its large error on returns also survives a one-case change.
The results justify preserving the event data independently of this
predictor. A separate protocol excludes the potentially exposed 119th.
It conditionally reserves a later Congress, subject to a new exposure
audit and complete source reconciliation.

The main empirical gain is the ability to tell which decision a number
describes. That distinction also matters in a controlled experiment.
An almost unchanged number of winners can coexist with hundreds of
different outcomes for individual proposals.
:::

::: page
## References

::: bibliography
Ainsley, C., C. J. Carrubba, B. F. Crisp, B. Demirkaya, M. J. Gabel and D. Hadzic. 2020.
[Roll-call vote selection: Implications for the study of legislative politics](https://doi.org/10.1017/S0003055420000192).
*American Political Science Review* 114, 691–706.

Bussing, A. 2021. [Majority party strategy and suspension of the rules in the House](https://doi.org/10.1111/lsq.12302).
*Legislative Studies Quarterly* 46, 921–959.

Bussing, A. and S. A. Treul. 2022. [Majority party agenda setting: Picking fights or avoiding them?](https://doi.org/10.1111/lsq.12354)
*Legislative Studies Quarterly* 47, 605–637.

Casas, A., M. J. Denny and J. Wilkerson. 2020.
[More effective than we thought: Accounting for legislative hitchhikers reveals a more inclusive and productive lawmaking process](https://doi.org/10.1111/ajps.12472).
*American Journal of Political Science* 64, 5–18.

Clinton, J. D. and J. Lapinski. 2008. [Laws and roll calls in the U.S. Congress, 1891–1994](https://doi.org/10.3162/036298008786403097).
*Legislative Studies Quarterly* 33, 511–541.

Delano, R., A. Rudkin and I. S. Kim. 2025. [Bulk ingestion of congressional actions and materials dataset](https://doi.org/10.1038/s41597-025-05737-8).
*Scientific Data* 12, 1567.

Dion, D. and J. D. Huber. 1996. [Procedural choice and the House Committee on Rules](https://doi.org/10.2307/2960347).
*Journal of Politics* 58, 25–53.

Dion, D. and J. D. Huber. 1997. [Sense and sensibility: The role of rules](https://doi.org/10.2307/2111681).
*American Journal of Political Science* 41, 945–957.

Hudiburg, J. A. 2022, 2025a, 2025b. *Suspension of the Rules: House Practice in the*
[116th Congress](https://www.everycrsreport.com/files/2022-12-07_R47327_f4f8e8a3404aaeae43c2397774cf81475b65ea34.pdf#page=15),
[117th Congress](https://www.everycrsreport.com/files/2025-07-03_R48591_1b2ae6f2b5c29da06b85fe862e097ef72783e013.pdf#page=16)
and [118th Congress](https://www.everycrsreport.com/files/2025-08-27_R48650_5f4f851217254c5e817ed57bc9206cc8f7850be6.pdf#page=15).
Congressional Research Service, R47327, p. 11, R48591, pp. 6 and 12–13, R48650, p. 11.

Krehbiel, K. 1997. [Rejoinder to “Sense and sensibility”](https://doi.org/10.2307/2111682).
*American Journal of Political Science* 41, 958–964.

Lynch, M. S., A. J. Madonna and J. M. Roberts. 2016.
[The cost of majority-party bias: Amending activity under structured rules](https://doi.org/10.1111/lsq.12133).
*Legislative Studies Quarterly* 41, 633–655.

Monroe, N. W. and G. Robinson. 2008.
[Do restrictive rules produce nonmedian outcomes? A theory with evidence from the 101st–108th Congresses](https://doi.org/10.1017/S0022381607080152).
*Journal of Politics* 70, 217–231.

Wilkerson, J., D. Smith and N. Stramp. 2015.
[Tracing the flow of policy ideas in legislatures: A text reuse approach](https://doi.org/10.1111/ajps.12175).
*American Journal of Political Science* 59, 943–956.
:::

### Data and disclosure

::: note
The replication archive includes the original calibration, its audit,
both versions of the ledger, the analysis code and the generated ballots.
Primary records are identified in the supplement. OpenAI Codex assisted
with searches, extraction, coding, analysis, drafting, rendering and
verification. Its checks are not independent human review.
:::
:::
