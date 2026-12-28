# Review of the original development draw

The [protocol](../house-floor-attempt-study-protocol.md) fixes the draw.
An independent implementation recovered all 20 identifiers, ranks, stratum sizes,
XML hashes and action hashes. [Decisions and source locators](data/pilot-sources.csv)
include the two known examples under a separate flag. [Negative recheck](data/pilot-negative-check.csv)
covers the four development cases without a decision.

## Unit checks

The 20 development histories contained 16 bills with direct House passage
questions, 17 such questions and four subsequent questions on Senate changes.
Four bills had no identified direct question. Of the 17 passage questions, 14
used special rules and three used suspension. Two suspension decisions were by
voice. The Clerk's individual records reproduce the published yes and no totals
for the other 15 and all four subsequent decisions. The printed roll numbers
locate those decisions in the Congressional Record. Voice votes carry no counts.
The 20 were selected by stratum, so these counts cannot estimate frequencies
among all introductions.

* For H.R. 6538 (117th), the motion on June 21, postponement, unfinished
  business and failed roll 289 on June 22 form one attempt. Roll 307 on July 13
  followed a new grant. Section 8 of H. Res. 1224 adopted the committee substitute.
  A rule adopting text does not itself grant members the right to offer amendments.
* H.R. 266 (116th) and H.R. 1868 (117th) passed under special rules. Their later
  suspension motions concerned Senate changes. For H.R. 266 the authority is
  section 1 together with the list in section 2(c) of H. Res. 28.
* H.R. 3055 (116th) returned under section 1 of H. Res. 708 for a motion to
  concur with an amendment (Rules Committee Print 116-38). For H.R. 5305 (117th)
  the order agreed by consent on September 29 (H5549) made the motion available.
  The decision on September 30 was a recorded vote.
* H.R. 6237 (116th, H5738) and H.R. 3544 (117th, H5960) passed as amended by
  voice under suspension. A text change in the motion and an opportunity to
  offer a floor amendment are different observations.
* A separate raw-XML read found no candidate actions in the four negatives.
  Neither the 2,805 H.Res. histories and related-bill fields, the survey
  index nor the 1,948 indexed Voteview rolls in those Congresses identified a
  link. The roll index cannot detect voice votes. This establishes absence in
  those fields, with indirect effects outside the indexes still possible.

## Known examples outside the draw

H.R. 9495 (118th) failed 256–145 under suspension and passed 219–184 under
section 2 of H. Res. 1576. H.R. 4366 passed the House in July 2023. The
November 1 Senate action on S.Amdt. 1092 belongs to the Senate. On March 6,
2024 section 1 of H. Res. 1061 deemed the House to have concurred with an
amendment. The 339–85 vote under suspension concerned that resolution. Its
threshold and totals belong to the carrier.

## Reproduction and limits

From the project root run `make house-floor-attempt-pilot-check`. The scripts
in `code/` accept the original pinned BillStatus archive directory.
`primary.py pilot EVIDENCE OUTPUT` also uses the pinned activity surveys, Clerk
XML in `EVIDENCE/clerk/YYYY-NNN.xml`, engrossed rules and House daily editions
under their GovInfo filenames in `EVIDENCE/records/`, plus Poppler's pdftotext.
`negatives.py EVIDENCE OUTPUT` uses the two Voteview indexes named in its output.
The decision keys came from reading the histories and linked documents. The
second pass checks identities, votes, thresholds, survey anchors and text
locators without taking a classifier's predictions as input. These are
source cross-checks by one AI-assisted workflow. Independent human coding
and a human reliability estimate remain unavailable.
