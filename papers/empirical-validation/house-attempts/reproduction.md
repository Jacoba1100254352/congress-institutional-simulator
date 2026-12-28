# Rebuilding the House attempt study

All paths in this guide are relative to this directory. The repository
command is `make -C papers/empirical-validation/house-attempts check rebuild`.
The independent packet supplies a shorter root Makefile that forwards
`make check` and `make rebuild` here. Verify its SHA-256 list before
and after running with `python3 verify.py` from the packet root. Use a
fresh extraction for each audit. All analysis output goes under
`../../../out/house-attempts`. The root Java build recreates
`../../../out/main` and `../../../out/congresssim.jar`.

## Offline analysis

Use a POSIX shell, Make, JDK 21 and Python 3.11 or later with its standard
library. The reference run used Microsoft OpenJDK 21.0.11 and CPython
3.15.3. Keep `java` and `javac` from the same installation on PATH.
The Makefile specifies Java release 21. Leave `APP_CP` and `JAVA_BIN`
unset to use the local build. No network, repository history, third-party
Python libraries or credentials are required.

1. `make check` verifies the original chamber audit and deterministic
   sample against committed inputs. It runs the tests, checks issue
   coverage, matches all reviewed questions, reconciles the sampled
   negatives, independently recomputes both score tables, and checks
   the article and evidence tables against the underlying results.
2. `make rebuild` compiles the simulator and separate trial. It reruns
   the frozen 118th test, replays all 618 orders, the adjudication, the
   29,335 bill outcomes, committee chronology, both forecast editions,
   the motion and publication comparisons, the amendment links, the
   reading file, paired ballots and the diagnostic of route membership. It generates the
   potential votes in Java and replays the complete experiment in Python.
   The last check compares 52 result files,
   both retry tables and the uncompressed Java vote table byte for byte.
   Recompression can change gzip wrappers. Two further files are retained
   source checks, `results/index-comparison.csv` and
   `results/negative-checks.csv`. See below.
3. `make ordered-grid` here additionally reruns the original 1,445
   calibration candidates on all 20 development seeds and the 30 test
   seeds. This is the slower historical replay. Its input targets are
   the **old** panel and thresholds. It checks every development row,
   deletion stability, the seed table, 26 uncertainty summaries, metrics
   and the failed temporal test. Nothing is selected using the new ledger.

[The archived design](../house-agenda-control-calibration-specification.md)
records the original selection. The triple (0.680, 0.475, 0.750) occupies
zero-based position 968 in the development grid. The original simulator
uses a scenario-indexed random stream. In a diagnostic, rerunning the
first development seed as a singleton changed floor access from 41 to
40 of 720. Use the exact grid order for that stage. The test was run as a
singleton originally. The new paired experiment assigns shocks by world,
proposal, stage and voter instead. Its settings, hashes, seeds, bootstrap
and comparisons are in [the trial lock](trial-lock.md). The [future test](prospective-v1.md)
still uses the sealed first edition, even after the retrospective correction.

## Manuscript production

The editable [article](paper/when-bills-return.md) and [supplement](paper/evidence.md)
have standalone HTML and tagged PDF editions. Document production is
separate from the standard-library analysis. From this directory run
`make paper-check` to rebuild into temporary storage. The reference
run used Pandoc 3.15, WeasyPrint 70.0, Poppler 26.12.0 (`pdfinfo`,
`pdffonts`, `pdftotext`), qpdf 12.4.4 and installed
[STIX Two Text](https://github.com/stipub/stixfonts) and
[Carlito](https://github.com/googlefonts/carlito) fonts. Both fonts
use the SIL Open Font License. The PDF embeds subsets.

The check compares HTML and the plotted SVG byte for byte. It compares
normalized PDF text with page breaks, then checks URLs, headings, table
and figure tags, margins, font embedding and metadata. Engine and font
versions can affect layout. The checks are not certification of PDF/UA
compliance. Use the HTML for reflow and the exact numerical tables for
the intervals. To regenerate the editions in place after editing source,
use `make paper`. Doing so changes the archival inputs.

## Optional archival inputs

The [same-day audit](same-day-findings.md) has its own optional
PDF replay. It checks 22 Record issues, five Journal files and four
committee reports. The 33 retained rows and offline join checks
ship with the analytical packet. These PDFs are separate from the
official-input ZIP below.

The local `house-official-inputs.zip` companion contains only six pinned
GovInfo BillStatus archives, three Rules Committee survey documents and
3,193 individual House Clerk XML files. It is separate from the code
archive. Run the following from this study directory, replacing the path
with the location of that file.

    python3 code/primary_packet.py /path/to/house-official-inputs.zip --check

This checks the exact member list and every outer member hash before use.
It checks 29,335 bill-level hashes over 166,060 H.R. actions. It rebuilds
eleven tables in temporary storage, including both candidate history
extracts, the 48 full sample histories, the H.Res. reference index, the
3,193 recounts, eight paired ballot matrices, committee clocks, 2,433 amendment descriptions,
354 survey links and the order texts with report citations. The order
HTML itself comes from the main packet. The negative search rereads the
underlying XML using different criteria from the first classifier.

For the additional Voteview comparison, supply `--external /path/to/checks`
with the three roll-call files in `voteview/H116.csv` through
`voteview/H118.csv` beneath that path. The [receipt](results/index-comparison.csv)
gives URLs and SHA-256 values. This optional check compares all 1,367
mapped questions and revisits the negatives including the index. The
analysis uses Clerk totals. A different Voteview revision will not
reproduce the same receipt. The packet does not redistribute those files.

To reconstruct the official companion from matching local sources, use
`python3 code/primary_packet.py /path/to/new.zip --create-from /path/to/checks --cache-parent /path/to/cache`.
The first directory contains `clerk/YYYY-NNN.xml`. The second contains
`govinfo-billstatus/` and `house-rules-surveys/`. See
[archive pins](data/archive-pins.csv), [Clerk URLs](data/clerk-index.csv)
and [survey sources](data/survey-checks.csv). Later releases of a mutable
bulk archive may have a different hash. Treat them as new source versions.

## Documentary collection boundary

The packet supplies derived evidence, identifiers, locators, checksums and
the extraction code. It does not bundle complete daily Records, the full
Journal and calendars, third-party journal articles, every weekly PDF,
or CRS reports. The two offline commands compare the retained evidence.
They do not perform a new review of pages, prove that an unprinted motion
never occurred, or supply a human agreement rate.

* [The Record extension](record-extension.md) defines the correction.
  [Issue inventory](data/coverage/issue-inventory.csv) specifies the
  source section, folder, URL, PDF and text hashes. [Metadata](data/coverage/issue-metadata.csv)
  and [sitemaps](data/coverage/sitemap-pins.csv) fix the discovery snapshot.
  `inventory.py` and `check_coverage.py` audit coverage.
  `reverse.py` and `motion_audit.py` build the lead and exception
  files. `renewals.py` checks withdrawals, including the Journal where
  available. `calendar_scan.py` supplies the separate calendar screen.
* `record_evidence.py` identifies printed rolls and collective motions.
  `verbal.py` handles the 1,126 unrecorded direct questions.
  `primary.py` checks pilot decisions. `details.py` checks division
  and consent orders. The latter documents and the rule readback are
  separate evidence from the 618 files scanned by `order_inputs.py`.
* `record_bodies.py` extracts motion bodies and engrossments from
  the [pinned sources](corrected/printing-locators.csv).
  `postings.py`, `posted_text.py`, `editions.py` and
  `correction_text.py` support the dated [text review](text-findings.md).
  `engrossments.py` and optional fetch modes may access the network.
  The additional amendment and group-vote locators are in
  [the amendment review](amendment-findings.md) and
  [the suspension comparison](suspension-check.md).
* Raw extraction used Poppler `pdftotext` 26.12.0. Match hashes before
  using a cached extraction. PDF segmentation and hyphenation can change
  across versions. Use the source-specific `--help` and a separate
  scratch output for recollection. Preserve the locked files when
  investigating an updated source.

## Reuse and review

This is an independent analysis of public records. The source agencies
remain the authoritative publishers. See the [GPO public-domain and
copyright notice](https://www.govinfo.gov/about/policies) and
[congressional bill documentation](https://www.govinfo.gov/help/bills).
U.S. government work can be accompanied by third-party material.
Recheck rights for the intended jurisdiction, dataset and use before
redistribution. Citation of an article or archive is not a transfer of
rights. No project software license is assigned here. Keep public source
access, redistribution rights, anonymized review, archival registration
and author certification separate.
