# Paper Build

The working ACM CI manuscript is
`paper/acm-ci-framework/acm-ci-framework.tex`, formatted with ACM's
`acmart` LaTeX class for double-blind review. The ODD+D technical appendix is
`paper/technical-appendix/odd-d-appendix.tex`.

## Review status

The manuscript is an anonymous author review revision. The historical
[CI 2026 instructions](https://ci.acm.org/2026/general-submission-instructions.html)
specify single-column anonymous review. The additional nonacm option suppresses
a submission notice during author review. The operative venue, disposition
of the earlier manuscript, author declarations and permissions remain open.
The 6,000-word check preserves the earlier convention.

The worked comparison is documented in [the design](evidence/contrast-design.md).
Use `make framework-contrast-check` to rerun all six panels and verify the
unrounded focal cells. The ordinary build checks the retained cells against
the rounded campaign and seed summaries and verifies the generated tables.

The review PDFs have visible line numbers and are untagged. Reflowable copies
of the [article](evidence/framework.html) and [appendix](evidence/odd-d-appendix.html)
use native MathML, labeled tables and linked citations. The diagram has a
text description. Two data tables give the plotted series and points.
Python checks both copies offline. To refresh them after regenerating the
figure inputs, use Pandoc 3.15 and `python3 paper/scripts/reading_copy.py --write`.

## Template Source

The bundled `acmart` class reports version 2.16, dated August 27, 2025. The ACM
portal ZIP blocked direct command-line download during setup, so the local class
files were generated from the maintained CTAN `acmart` package:

- `acmart.cls`
- `ACM-Reference-Format.bst`
- `template/ACM-README`
- `hyperxmp.sty`, vendored because TeX Live Basic cannot install that package
  in user mode

Do not edit the ACM class or override its spacing, margins, or style settings.

If building with a minimal TeX Live Basic install, the missing dependencies can
be installed in user mode with:

```sh
tlmgr init-usertree
tlmgr --usermode install acmart xstring zref preprint comment draftwatermark environ framed libertine ncctools newtx pbalance totpages inconsolata trimspaces ifmtarg fontaxes kastrup
```

## Build

```sh
make paper
```

`make paper` first regenerates the main comparison campaign, then
generates the mechanism diagnostics tables from the ablation,
manipulation-stress, and empirical-bridge reports before compiling the PDF.
Word-count compliance can be checked with:

```sh
make paper-word-count
```

The review checks for word count, anonymous PDF text and metadata, generated
figure label bounds, table/figure consistency, empirical-boundary consistency,
three-Congress GovInfo lifecycle-census integrity, frozen temporal-replication
results, 11-Congress executive-action diagnostic consistency, and rendered-PDF
sanity run with:

```sh
make paper-checks
```

The no-network artifact reproduction path is:

```sh
make reproduce-paper-offline
```

Build the anonymous review supplement with:

```sh
make supplement-anonymous
```

Run the selected multi-seed robustness report with:

```sh
make seed-robustness-check
```

Check optional raw empirical comparison input readiness with:

```sh
make validation-readiness
```

Compute empirical comparison summaries from any optional raw inputs that are
present with:

```sh
make empirical-validation
```

Map optional raw empirical summaries to the simulator flow-check proxies with:

```sh
make empirical-bridge
```

Regenerate and verify the three complete legislative-lifecycle censuses, the
two external-Congress no-refit transport results, and the 11-Congress
executive-action diagnostic with:

```sh
make govinfo-executive-action-panel
make legislative-lifecycle-temporal-replication
make govinfo-bill-census-check
```

Run mechanism ablations and manipulation stress tests with:

```sh
make ablation-analysis
make manipulation-stress
make mechanism-diagnostics
```

Report the representative scenario catalog composition with:

```sh
make catalog-breadth
```

For public, non-anonymous releases after review, write a provenance manifest
with:

```sh
make public-provenance
```

The generated PDFs are written to:

```text
paper/acm-ci-framework/acm-ci-framework.pdf
paper/technical-appendix/odd-d-appendix.pdf
paper/pdf-manifest.json
```

The intermediate build directory is ignored by Git. The stable
`paper/acm-ci-framework/acm-ci-framework.pdf` and
`paper/technical-appendix/odd-d-appendix.pdf` artifacts are intentionally
tracked so the repository contains the current paper PDFs without requiring a
local LaTeX build first. `paper/pdf-manifest.json` records stable source and
extracted-text hashes for those PDFs; run `make paper-checks` before treating
paper-facing output as ready.

Publication-splitting notes are kept under `paper/notes/` for project planning.
They are not part of the anonymous review artifact.
