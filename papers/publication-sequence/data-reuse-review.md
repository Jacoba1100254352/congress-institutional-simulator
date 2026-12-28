# Study files and reuse review

Reviewed 28 December 2026. Keep the historical files and the full
`make supplement-anonymous` ZIP for local verification. Use
[the study-specific builders](replication/README.md) to prepare the
smaller review copies. External sharing, a project license and a deposit
remain separate author decisions. This is an inventory of source
conditions and open questions, not a grant of permission.

## What the four review packets need

* The framework package contains the simulator, project-defined
  calibration ranges, synthetic results, the House procedure panel and
  aggregate or measure-level diagnostics. The paired comparison uses
  the generated worlds. It does not require comparative country rows,
  individual survey responses, campaign donations or court observations.
* The House package uses legislative records, roll calls, source
  locators and document comparisons. Its optional source packet includes
  government bill histories, Rules surveys and Clerk vote XML. The
  separate Voteview comparison is excluded. The veto package uses
  GovInfo-derived bill, joint-resolution and vote panels. The strategic
  packet uses synthetic cases.
* Retain [GovInfo provenance](https://www.govinfo.gov/about/policies),
  [Clerk roll calls](https://clerk.house.gov/Votes) and [Rules survey
  references](https://rules.house.gov/resources/surveys-and-journals-activities).
  The Government Publishing Office distinguishes federal work made in
  official duties from third-party material within a federal document.
  Check specific enclosures, submitted statements and reproduced material
  before distributing any raw document bundle. Source URLs and record
  identifiers permit a smaller distribution where needed.

## Inherited inputs that need a decision

The following items predate the revision. The [source registry](../../data/validation/source-registry.csv)
and raw-file metadata record collection details. A successful offline
build establishes which files were used. It does not settle reuse rights.

| Material | What to resolve before wider distribution |
|---|---|
| [Comparative institutions](../../data/validation/raw/comparative_institutions.metadata.md) | The raw file contains 130 country rows, including direct DES and POLCON fields obtained via QoG. Both the raw linkage and corresponding report repeat country-level values. [QoG's usage terms](https://datafinder.qog.gu.se/downloads) direct redistribution requests to the original providers. Establish rights for the exact extracts from [Bormann and Golder](https://datafinder.qog.gu.se/dataset/gol) and [Henisz](https://datafinder.qog.gu.se/dataset/h), or omit rows and affected derivatives and provide retrieval instructions. This also warrants review of the inherited public repository. |
| Judicial and legislative constraints in those same files | [Our World in Data](https://ourworldindata.org/grapher/judicial-constraints-on-the-executive-index) retains [provider-specific terms](https://ourworldindata.org/grapher/legislative-constraints-on-the-executive-index). The [V-Dem dataset](https://www.v-dem.net/data/the-v-dem-dataset/) currently specifies CC BY-SA 4.0. Identify the release actually served at extraction and meet applicable attribution and share-alike terms. A legislative-constraints score is not observed legislative productivity. |
| Roll calls and judicial coding | Preserve the [Voteview citation and download guidance](https://voteview.com/data). For the [Supreme Court Database](https://scdb.la.psu.edu/data/2025-release-01/), the extract is case-centered, 2025 Release 01. [Cite the release](https://scdb.la.psu.edu/how-to-cite-us/) and confirm redistribution conditions for these third-party files and derivatives. |
| Survey, money and comments | Preserve exact survey versions, permissions and question wording. The [Cumulative CES](https://doi.org/10.7910/DVN/II2DB6) extract records version 11.0 and CC0. Check separate annual instruments independently. The [FEC restrictions](https://www.fec.gov/legal/regulations/104.15/) cover sale and certain uses of contributor information. Keep contributor contact details out. Inspect public-comment text, embedded attachments, lobbying disclosures and any identifiers separately. |
| TeX dependencies | The full package contains generated `acmart.cls` and `hyperxmp.sty`. Preserve notices and check original source availability and copying conditions under the [class](https://ctan.org/pkg/acmart), [package](https://ctan.org/pkg/hyperxmp) and [LaTeX Project Public License](https://www.latex-project.org/lppl/lppl-1-3c/). The BibTeX style's header declares it public domain. The smaller framework package uses separately installed templates. |

## Before release

1. Retain the original archive, hashes, provenance and prior manuscript
   record. Resolve the country-file issue with the author before changing
   an already tracked historical extract or publishing a new full archive.
2. Audit the exact distribution list against the original sources and
   permissions. Include attribution, version, usage conditions, data
   availability, privacy review and instructions for omitted data.
3. Obtain the author's decision on licensing project-owned material.
   Record any venue-specific anonymization and disclosure decisions and
   obtain approval before external transfer. Apply the separate
   [software and archival checklist](../../RELEASE.md).
