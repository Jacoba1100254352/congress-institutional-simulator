# Reproducing the four studies

Use separate clean directories. The article and companion archives
share a Java implementation but answer different questions. Their
Make targets use different entry points. All four analytical rebuilds
can run without credentials or network access. Use GNU Make, Python
3.11 or newer and a Java 21 JDK. The TeX and House document checks
also need the [framework](../../../paper/README.md) and
[House](../../empirical-validation/house-attempts/reproduction.md)
typesetting tools respectively.

## Framework

From the checkout root, with the intended sources committed, run

```sh
make test
make reproduce-paper-offline
make framework-contrast-check
make supplement-anonymous
make clean-regeneration-check
```

The second command includes `paper-checks`. In a fresh extraction of
`dist/congress-institutional-simulator-anonymous.zip` enter its sole
top-level directory and repeat the first three commands. Compare
`paper/pdf-manifest.json`, the campaign, analysis tables, and all
distributed non-PDF files to the extracted originals. PDF dates can
change. Compare normalized text, page counts, references and renderings.
The Git diff gate applies to the checkout. It cannot audit an extraction
without Git metadata.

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
Voteview comparison data remain separate. The distributed files cover
the reported analysis. They do not constitute a general data license.

| Study | Fixed evidence and uncertainty | Interpretation |
|---|---|---|
| [House](../../empirical-validation/house-attempts/claims.md) | 29,335 introductions. The original census and score are retained alongside the Record correction. The procedural trial uses seeds 2026122801 through 2026122880 and matched worlds. | The 118th was already exposed. Use the [prospective protocol](../../empirical-validation/house-attempts/prospective-v1.md) only if its eligibility conditions hold. |
| [Strategic](../../robustness-failure-modes/portfolio-sensitivity/claims.md) | The fixed 30-seed runs precede two new disjoint panels. [The design](../../robustness-failure-modes/portfolio-sensitivity/design.md) specifies 192 paired settings per panel. Repricing and targeting are secondary. | Unique failures and mean excess are distinct. A full paper would need a stable result and a defensible mechanism for recovery. |
| [Veto](../../empirical-validation/veto-transport/README.md) | Expanding deterministic refits for eight test Congresses. Exact veto counts, score denominators, class contributions and period omissions are reported separately. | Nine vetoes in the ordinary-bill tests. Removing one of the six additional periods can change the sign of the log-loss difference. |

## Verification record

The independent extractions used OpenJDK 21.0.11 and CPython 3.15.3.
The packets below can be identified without reference to a working
directory or a local author record. The counts include `SHA256SUMS`
itself. Every listed member was unchanged after the offline rebuild.

| Packet | Members | SHA-256 |
|---|---:|---|
| House | 412 | `508c3589f06e37b81b1180f9749768310d9946b13b460afd3eaa4693cf813ace` |
| Strategic | 252 | `f25e26a7bcebb645b9ecbde1839b84305cb8e933ae4a8ccb133fbaff7a494b74` |
| Veto | 22 | `e0a47e17680146c6ed98a36bc6427228fd763d7a4bcbc17bd16186eced8b23e1` |

ZIP compression and TeX environments can differ. Check uncompressed
members against the manifests and compare substantive outputs before
drawing conclusions from a different container hash. Clean extraction,
alternate programs and document comparison are technical checks. Human
review, author declarations, reuse permissions and [archival release](../../../RELEASE.md)
are separate decisions.
