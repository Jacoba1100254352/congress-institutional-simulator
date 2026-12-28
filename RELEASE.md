# Release Checklist

Status: pre-release metadata scaffold. This repository is not yet a citable archived release.

## Current Candidate

- Candidate version: `0.1.0-dev`
- Release target: first public software/artifact release after manuscript review or repository unmasking
- Repository: `https://github.com/Jacoba1100254352/congress-institutional-simulator`
- Citation metadata: `CITATION.cff`
- Software metadata: `codemeta.json`

## Required Before Public Release

1. Record the author's explicit license decision before adding a root `LICENSE`.
   Inventory software, bundled templates, data, derived aggregates and figures
   separately. Check attribution, redistribution, update and privacy terms for
   each source. Keep restricted caches and individual survey responses outside
   release archives. A code license does not establish permission to redistribute data.
2. Run a clean-clone reproduction audit:

```sh
make test
make reproduce-paper-offline
make supplement-anonymous
git status --short
```

3. Save the clean-clone command log and environment versions.
4. Confirm the anonymous supplement excludes identity-bearing and planning/private files.
5. Create a version tag after the clean-clone audit passes.
6. Verify the source revision, artifact checksums, version, author records,
   third-party notices, release notes and citation metadata together. Obtain
   approval before any archival deposit. Verify the assigned identifier on the
   archive and update `CITATION.cff` and `codemeta.json` with the final metadata.

## Public Artifact Contents

The public release should include source code, Makefile workflows, Java 21 and reproduction docs, generated validation/source-boundary reports, paper-facing figures/tables, the ACM framework manuscript, the ODD+D appendix, citation metadata, software metadata, license metadata, and release/archive metadata.

## Anonymous Review Boundary

Identity-bearing public metadata such as `CITATION.cff`, `codemeta.json`, and this release checklist should remain outside the anonymous supplement until review unmasking or public release packaging.
