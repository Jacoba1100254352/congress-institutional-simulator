# Record-first coverage check

**Deviation after scoring.** On December 27 (Eastern), reviewing the 74
candidate histories without a substantive question uncovered 117 H.R. 978.
The pinned member lists a September withdrawal of the previous suspension
motion and its ordered vote. It omits the July 26 motion. The [printed
question](https://www.govinfo.gov/content/pkg/CREC-2021-07-26/pdf/CREC-2021-07-26-house.pdf)
and the [September 29 withdrawal](https://www.govinfo.gov/content/pkg/CREC-2021-09-29/pdf/CREC-2021-09-29-house.pdf#page=41)
establish direct access under the locked definitions. No failed vote occurred.
The original panel and classifier both missed that access. The example
was found from a bill-history lead, outside the 12 sampled negatives.
The held-back results are already known. Another candidate, 117 H.R. 4791,
has an objection to consent and requires separate handling.

Before expanding this reverse search, preserve the already-scored
[BillStatus analysis](results/aggregate-errors.csv) and all old route
results at `f1ebe94`. Keep the pilot, original coding, excluded records,
known fixtures, secondary alterations and earlier prospective seal
distinguishable. No scoring parameter, synthetic world or primary
measurement definition changes.

## Reverse pass

1. Enumerate daily editions independently of bill labels using the
   [GovInfo collection inventories](https://www.govinfo.gov/sitemaps)
   for 2019–24 and existing identified issues. Check extra books and
   Congress boundaries, report missing editions and distinguish days
   with no sitting from failures of retrieval. Look for gaps in issue
   and House page numbering. Include the close of the 118th only.
2. From the House text, extract affirmative calls, suspensions,
   deferred business, consideration under special rules and consent
   candidates, including measures without bill-action leads. Separate
   an actual motion from a remark, a grant and an unsuccessful request.
   Link physical page and content hash to each exception. Check the
   2021 House Journal for the newly observed motion. Reconcile unused
   grants, decisions, exclusions and duplicate or out-of-scope mentions.
3. Incorporate supported additions as a separate, auditable correction.
   Keep withdrawals, vacaturs, open cases and negative votes distinct.
   A return requires a resolved failed vote first. Prior outcomes cannot
   move an opening clock earlier. Preserve ambiguity as bounds and
   document which unobserved omissions those bounds cannot address.
4. Recompute affected denominators, ordered committee visits and the same
   forecasts for both targets. Report the change from the first census.
   The original historical tolerance remains tied to its original frame.
   All exploratory extensions use the exposed Congresses. A new
   measurement definition would require a separately dated prospective
   protocol before using an unseen endpoint.
