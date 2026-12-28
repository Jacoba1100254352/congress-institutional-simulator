# Reproducing the four studies

Use separate clean directories. The article and companion archives
share a Java implementation but answer different questions. Their
Make targets use different entry points. All four analytical rebuilds
can run without credentials or network access. Use GNU Make, Python
3.11 or newer and a Java 21 JDK. The TeX and House document checks
also need the [framework](../../../paper/README.md) and
[House](../../empirical-validation/house-attempts/reproduction.md)
typesetting tools respectively.

## Framework comparison

The smaller packet is the first choice for local review. It omits
country rows and template copies that need a [reuse decision](../data-reuse-review.md).
From the checkout root, run

```sh
python3 papers/publication-sequence/replication/framework.py
```

Extract `dist/studies/framework-core.zip` in an empty directory. From
there, run

```sh
python3 verify.py
make check rebuild
python3 verify.py
```

This runs the Java tests and the six panels. It checks the complete v21
campaign byte for byte, 396 seed summaries at published precision, 888
unrounded cells, 324 paired comparisons and 96 summaries. The smaller
packet retains the wider empirical exhibits as fixed evidence. The
article's `reproduce-paper-offline` command applies to the full checkout.
For a local document build with matching templates installed separately,
use `make typeset TEMPLATE_DIR=/path/to/templates` as explained in the
[packet instructions](framework-review.md.in). The checkout and both
clean builds produced the same normalized text and the same page images
at 92 dpi for the eight-page article and eighteen-page appendix.

## Full framework preservation copy

From the checkout root, with the intended sources committed, run

```sh
make test
make reproduce-paper-offline
make framework-contrast-check
make supplement-anonymous
make clean-regeneration-check
```

The second command includes `paper-checks`. Keep this larger ZIP for
local audit pending the data and template review. In a fresh extraction of
`dist/congress-institutional-simulator-anonymous.zip` enter its sole
top-level directory and repeat the first three commands. Compare
`paper/pdf-manifest.json`, the campaign, analysis tables, and all
distributed non-PDF files to the extracted originals. PDF dates can
change. Compare normalized text, page counts, references and renderings.
The Git diff gate applies to the checkout. It cannot audit an extraction
without Git metadata.

The revised full preservation archive had 856 entries and SHA-256
`4b71f7c0a799227658fbc828c0959ba49f8376cfda1e49b46117b668fa177b60`.
After regeneration the two PDF files differed in bytes. Their normalized
text and page images matched. All 854 other entries matched byte for
byte. The earlier 840-entry package is identified separately in the
[revision record](../framework-revision-record.md).

The [claim map](../../../paper/evidence/claims.md) links the estimates
to the full-precision panels. Retain the 46-by-37 scenario order and
the six panel definitions. The 120-world panel and first 24-world
panel both use seed 20260428. Counting them as independent understates
sensitivity. See the [revision record](../framework-revision-record.md)
for the original package and the [campaign comparison](../campaign-impact.md)
for input versions.

## House, strategic and veto packets

From a clean checkout, run

```sh
for study in house strategic veto
do
    python3 papers/publication-sequence/replication/pack.py "$study"
done
```

The builder reads committed, allowlisted files. It writes the three ZIPs
and their adjacent SHA-256 receipts under `dist/studies/`. Compare each
ZIP with its separate receipt before opening. Extract each into its own
empty directory. From that extraction root, run

```sh
python3 verify.py
make check
make rebuild
python3 verify.py
```

Run `make -C papers/empirical-validation/house-attempts paper-check`
in the House extraction for the article and evidence supplement. The
[House reproduction guide](../../empirical-validation/house-attempts/reproduction.md)
covers the additional historical grid and optional official-input ZIP.
The clean rebuild passed 59 House tests. The separate source checks
recovered 11 retained inputs and 12 sampled absences. For the
[33 date ties](../../empirical-validation/house-attempts/same-day-findings.md),
the document check uses 22 Record issues, five House Journal files and
four committee reports. These 31 PDFs have separate source hashes.
Voteview comparison data remain separate. The distributed files cover
the reported analysis. They do not constitute a general data license.

| Study | Fixed evidence and uncertainty | Interpretation |
|---|---|---|
| [House](../../empirical-validation/house-attempts/claims.md) | 29,335 introductions. The original census and score are retained alongside the Record correction. The procedural trial uses seeds 2026122801 through 2026122880 and matched worlds. | The 118th was already exposed. Use the [prospective protocol](../../empirical-validation/house-attempts/prospective-v1.md) only if its eligibility conditions hold. |
| [Strategic](../../robustness-failure-modes/portfolio-sensitivity/claims.md) | The fixed 30-seed runs precede two new disjoint panels. [The design](../../robustness-failure-modes/portfolio-sensitivity/design.md) specifies 192 paired settings per panel. Repricing and targeting are secondary. | Unique failures and mean excess are distinct. A full paper would need a stable result and a defensible mechanism for recovery. |
| [Veto](../../empirical-validation/veto-transport/README.md) | Expanding deterministic refits for eight test Congresses. Exact veto counts, score denominators, class contributions and period omissions are reported separately. | Nine vetoes in the ordinary-bill tests. Removing one of the six additional periods can change the sign of the log-loss difference. |

## Verification record

The clean extractions used OpenJDK 21.0.11 and CPython 3.15.3.
The packets below can be identified without reference to a working
directory or a local author record. The counts include `SHA256SUMS`
itself. Every listed member was unchanged after the offline rebuild.

| Packet | Members | SHA-256 |
|---|---:|---|
| Framework core | 237 | `d44d40009bb00ecde821380aebcb022491c0d277ed54240fb5153f5d80f68552` |
| House | 417 | `cbf2e663344d3251fe88d2981a96e52b2778c69a08eac7465121314a2026e8f0` |
| Strategic | 252 | `f25e26a7bcebb645b9ecbde1839b84305cb8e933ae4a8ccb133fbaff7a494b74` |
| Veto | 22 | `e0a47e17680146c6ed98a36bc6427228fd763d7a4bcbc17bd16186eced8b23e1` |

ZIP compression and TeX environments can differ. Check uncompressed
members against the manifests and compare substantive outputs before
drawing conclusions from a different container hash. Clean extraction,
alternate programs and document comparison are technical checks. Human
review, author declarations, reuse permissions and [archival release](../../../RELEASE.md)
are separate decisions.
