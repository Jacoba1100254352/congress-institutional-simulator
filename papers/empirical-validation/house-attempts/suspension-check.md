# Which suspension count agrees with the outside reports?

This comparison follows both scoring passes. Jane A. Hudiburg's
Congressional Research Service reports use Congress.gov. These are
external tabulations with overlapping underlying sources, not an
independent interview or an unseen test set. The three reports cover all
forms of legislation. Use their House-originated **bill** counts for this
comparison. The [pinned totals](data/crs-totals.csv) preserve the reports’
own initial-consideration denominator.

| Congress and report | Initial H.R. | Passed under suspension | Failed | Returned and passed under a special rule |
|---|---:|---:|---:|---:|
| [116, R47327, p. 11](https://www.everycrsreport.com/files/2022-12-07_R47327_f4f8e8a3404aaeae43c2397774cf81475b65ea34.pdf#page=15) | 645 | 643 | 2 | 1 |
| [117, R48591, pp. 12–13](https://www.everycrsreport.com/files/2025-07-03_R48591_1b2ae6f2b5c29da06b85fe862e097ef72783e013.pdf#page=16) | 607 | 599 | 8 | 6 |
| [118, R48650, p. 11](https://www.everycrsreport.com/files/2025-08-27_R48650_5f4f851217254c5e817ed57bc9206cc8f7850be6.pdf#page=15) | 545 | 536 | 9 | 1 |

All twelve cells coincide with the [ledger counts for **decided**
suspension passage motions](corrected/report-comparison.csv). All eleven
named nonreturns match the footnotes. CRS also identifies H.R. 549
and H.R. 9495 as successful returns. These totals already establish the
historical pattern. The contribution here is a measure-level sequence
including procedural authority, text and the risk set.

Access differs from a final question. The [Record check](record-extension.md)
identified an additional withdrawn motion on 117 H.R. 978. Counting that
bill gives 608 first suspension bills rather than 607. The totals permit
this reconciliation without showing whether that bill was in the CRS
working data. Across the three Congresses, 1,973 bill-level suspension
passage entries include 172 vacated proceedings and four withdrawals.
Three withdrawals had renewed motions, so 1,797 distinct bills received
a decision and one did not. The four other failed votes in the full
23-vote risk set were under special rules.

## Multiple measures on one motion

[R48591, p. 6](https://www.everycrsreport.com/files/2025-07-03_R48591_1b2ae6f2b5c29da06b85fe862e097ef72783e013.pdf#page=10)
counts 191 measures under multi-measure motions. The [printed lists](data/bundle-members.csv)
reconcile to 191 different identifiers across the 17 Clerk votes. They
contain 172 initial House bill passage items, two House concurrences
(H.R. 5641 and H.R. 7077), nine Senate bills and eight House resolutions.
The two concurrences concern already-passed House bills. Counting all
191 as initial House bill passages would add 19 spurious entries.
Only 174 are H.R. items. None has an item-specific vote count on that
collective decision.

[Recheck code](code/benchmarks.py) reads the comparison data offline.
With `--evidence DIR --out OUT` it also verifies the report and Record
PDF hashes, locates counts, outcomes and footnotes, parses the full lists
and checks the Clerk questions. Use `DIR/crs/47327.pdf`, `48591.pdf`
and `48650.pdf` from the links above and the listed daily House PDFs in
`DIR/records`. Compare `OUT/bundle-members.csv` to the saved data.
The study records no external individual coder’s judgment.
